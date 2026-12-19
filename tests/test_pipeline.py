"""End-to-end: run the demo and check that the known effect is recovered."""

import json
from pathlib import Path

import pytest
import yaml

from acer.config import load_config
from acer.pipeline import run_all, run_stage
from acer.run import GateError, RunContext

EX = Path(__file__).resolve().parents[1] / "examples" / "synthetic_multisite"


def make_cfg(tmp_path, demo_data, run_id):
    raw = yaml.safe_load((EX / "project.yaml").read_text())
    raw["project"].update(run_id=run_id, output_dir=str(tmp_path / "runs"))
    raw["variables"] = str(EX / "variables.yaml")
    raw["dag"]["expert"] = str(EX / "expert_dag.json")
    for s in raw["sites"]:
        s["path"] = str(demo_data / Path(s["path"]).name)
    raw["discovery"]["bootstrap"] = 8
    raw["discovery"]["cross_checks"] = ["ges"]
    raw["cohort"]["imputation"].update(m=5, iterations=5)
    raw["sensitivity"].update(placebo_reps=3, random_common_cause_reps=2, subset_reps=3, imputations=3)
    p = tmp_path / f"{run_id}.yaml"
    p.write_text(yaml.safe_dump(raw))
    return load_config(p)


def test_gate_blocks_without_signoff(tmp_path, demo_data):
    ctx = RunContext(make_cfg(tmp_path, demo_data, "gated"))
    run_stage(ctx, "01")
    with pytest.raises(GateError):
        run_stage(ctx, "02")
    ctx.signoff("01", "Tester", "approve")
    run_stage(ctx, "02")


def test_demo_recovers_true_effect(tmp_path, demo_data):
    cfg = make_cfg(tmp_path, demo_data, "e2e")
    ctx = RunContext(cfg)
    run_all(ctx, auto_approve_demo=True)
    truth = json.loads((demo_data / "truth.json").read_text())
    true_pooled = sum(v["true_ate_rd"] * v["n"] for v in truth.values()) / sum(v["n"] for v in truth.values())
    pooled = ctx.read_json("08", "pooled.json")["aipw"]
    assert pooled["ci_low"] < true_pooled < pooled["ci_high"]
    # discovery should propose the edge the expert DAG omitted, and identification should then include bmi
    ident = ctx.read_json("07", "identification.json")
    assert "bmi" in ident["adjustment_set"]
    assert "bmi" not in ident["adjustment_set_expert_dag"]
    # no site records the whole adjustment set: the estimate needs every site's data combined
    assert ident["sites_recording_full_set"] == []
    own = __import__("pandas").read_csv(ctx.dir / "09_sensitivity" / "own_variables_only.csv")
    assert not own[own.site != "pooled"]["valid_under_working_dag"].any()
    # pairs recorded together at no site are reported as untestable
    comp = __import__("pandas").read_csv(ctx.dir / "06_causal_discovery" / "dag_comparison.csv")
    assert (comp["verdict"] == "untestable").any()
    report = (ctx.dir / "10_reporting" / "report.md").read_text()
    assert "DEMO RUN" in report
    import zipfile
    names = zipfile.ZipFile(ctx.dir / "10_reporting" / "results_package.zip").namelist()
    assert not [n for n in names if "/cohort/" in n or "/harmonised/" in n or "/imputed/" in n]
