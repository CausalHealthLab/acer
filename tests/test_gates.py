"""An approval covers one run of one stage: reruns and config changes end it."""

import json

import pandas as pd
import pytest

from acer.config import Config
from acer.pipeline import build_working_dag
from acer.run import STAGES, GateError, RunContext


@pytest.fixture
def ctx(tmp_path):
    (tmp_path / "sap.md").write_text("plan v1")
    raw = {"project": {"run_id": "r", "output_dir": str(tmp_path), "seed": 1, "name": "n"}, "gates": {},
           "question": {"treatment": "a", "outcome": "y"}, "sites": [{"id": "s"}], "governance": {}, "privacy": {},
           "qc": {}, "cohort": {"inclusion": ["age >= 18"]}, "dag": {}, "sap": str(tmp_path / "sap.md"),
           "discovery": {"alpha": 0.01}, "identification": {}, "estimation": {"primary": "aipw", "learner": "gbm"},
           "sensitivity": {"imputations": 5, "placebo_reps": 3}}
    c = RunContext(Config(raw=raw, path=tmp_path / "project.yaml", variables={"a": {"tier": 2}}))
    for s in STAGES:
        run(c, s)
        c.signoff(s, "PI", "approve")
    return c


def run(c, stage):
    """Stand-in for a stage: one output and a manifest."""
    c.write_text(stage, "output.txt", "x")
    c.write_manifest(stage, [], "2026-01-01")


def approved(c):
    return [s for s in STAGES if c.is_approved(s)]


def test_nothing_changed_keeps_every_approval(ctx):
    assert approved(ctx) == list(STAGES)


def test_rerun_needs_a_new_signoff_and_puts_later_stages_out_of_date(ctx):
    run(ctx, "04")
    assert approved(ctx) == ["01", "02", "03"]
    assert "rerun since the last decision" in ctx.gate_status("04")
    assert ctx.gate_status("08").startswith("out of date: stage 04 was rerun")
    ctx.signoff("04", "PI", "approve")
    assert approved(ctx) == ["01", "02", "03", "04"]      # later stages used the old cohort
    with pytest.raises(GateError, match="Rerun from stage 05"):
        ctx.require_previous("07")
    ctx.require_previous("05")


def test_config_change_without_a_rerun_ends_approval_from_the_stage_that_uses_it(ctx):
    ctx.cfg.raw["cohort"]["inclusion"] = ["age >= 40"]
    assert approved(ctx) == ["01", "02", "03"]
    with pytest.raises(GateError, match="Rerun from stage 04"):
        ctx.signoff("06", "PI", "approve")
    ctx.cfg.raw["cohort"]["inclusion"] = ["age >= 18"]
    assert approved(ctx) == list(STAGES)                  # undoing the change restores them


@pytest.mark.parametrize("change, first", [
    (lambda r: r["question"].update(outcome="z"), "01"),
    (lambda r: r["discovery"].update(alpha=0.05), "06"),
    (lambda r: r["sensitivity"].update(imputations=9), "06"),
    (lambda r: r["estimation"].update(learner="logistic"), "07"),
    (lambda r: r["estimation"].update(primary="ipw"), "08"),
    (lambda r: r["sensitivity"].update(placebo_reps=9), "09"),
])
def test_each_setting_affects_only_the_stages_that_use_it(ctx, change, first):
    change(ctx.cfg.raw)
    assert approved(ctx) == [s for s in STAGES if s < first]


def test_dictionary_and_analysis_plan_edits_count(ctx, tmp_path):
    (tmp_path / "sap.md").write_text("plan v2")
    assert approved(ctx) == ["01", "02", "03", "04"]
    ctx.cfg.variables["a"]["tier"] = 1
    assert approved(ctx) == ["01", "02"]


def test_auto_gates_go_out_of_date_too(ctx):
    ctx.cfg.raw["gates"] = {"09": "auto"}
    ctx.write_manifest("09", [], "t", {"auto_gate_passed": True})
    assert ctx.is_approved("09")
    ctx.cfg.raw["qc"]["max_missing"] = 0.5
    assert not ctx.is_approved("09")


def test_approvals_from_older_versions_do_not_count(ctx):
    p = ctx.stage_dir("01") / "manifest.json"
    m = json.loads(p.read_text())
    del m["stage_config_hash"]
    p.write_text(json.dumps(m))
    assert approved(ctx) == [] and "older ACER" in ctx.gate_status("01")


def _decide(ctx, action, decision="accept"):
    ctx.write_json("05", "expert_dag.json", {
        "treatment": "a", "outcome": "y", "nodes": [{"name": "x", "tier": 1}, {"name": "a", "tier": 2}, {"name": "y", "tier": 4}],
        "edges": [["x", "a"], ["x", "y"], ["a", "y"]]})
    ctx.write_csv("06", "proposed_edits.csv", pd.DataFrame([
        {"action": action, "from": "a", "to": "y", "decision": decision, "decided_by": "PI", "reason": "frailty"}]))
    return build_working_dag(ctx)[0]


def test_accepting_a_hidden_cause_adds_a_latent_node_and_blocks_identification(ctx):
    dag = _decide(ctx, "add_latent")
    assert dag.g.nodes["hidden_a_y"]["latent"] and dag.g.has_edge("a", "y") and dag.validate() == []
    assert dag.minimal_adjustment_sets() == []            # not identified by adjustment


def test_rejecting_it_changes_nothing_and_unknown_actions_stop(ctx):
    assert _decide(ctx, "add_latent", "reject").minimal_adjustment_sets() == [{"x"}]
    with pytest.raises(GateError, match="Unknown action"):
        _decide(ctx, "add_hidden")
