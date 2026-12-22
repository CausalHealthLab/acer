"""Stage implementations. Each stage reads previous artefacts, writes its own,
writes a manifest and a gate request, and stops for sign-off."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from .config import Config
from .data.cohort import build_cohort, suppress, table1
from .data.harmonise import harmonise
from .data.impute import IMP_COL, SITE_COL, impute, missingness
from .data.quality import between_site_smd, quality_report, smd
from .discovery.multisite import (bootstrap_pc, check_implied_independencies, compare_with_expert,
                                  consensus, pdag_from_consensus, propose_edits)
from .discovery.crosscheck import run_cross_checks
from .discovery.overlap import (HIDDEN, bootstrap_fci_overlap, compare_overlap, consensus_overlap, fci_overlap,
                                fci_site, pair_coverage, propose_edits_overlap, summarise_site, test_implied)
from .discovery.pc import Background, pc
from .estimation.estimators import estimate, propensity, weights
from .estimation.meta import random_effects
from .estimation.mi import estimate_mi
from .graph import CausalDAG
from .reporting import _md
from .run import DEMO_SIGNER, STAGES, GateError, RunContext, _now
from .sensitivity import e_values_from_md, e_values_from_rd, refute


def _fmt(x, nd=4):
    return "NA" if x is None or (isinstance(x, float) and np.isnan(x)) else f"{x:.{nd}f}"


def _gate_request(ctx: RunContext, stage: str, done: list[str], results: list[str],
                  criteria: list[tuple[str, bool, str]], issues: list[str], decisions: list[str]) -> bool:
    ok = all(c[1] for c in criteria)
    rec = "approve" if ok and not decisions else ("revise" if not ok else "approve after decisions")
    lines = [f"# Gate {stage} request: {STAGES[stage]}", "",
             f"**Run:** {ctx.cfg.run_id} | **Prepared by:** ACER agent | **Time:** {_now()}", "",
             "## What was done", *[f"- {d}" for d in done], "",
             "## Key results (aggregates only)", *[f"- {r}" for r in results], "",
             "## Gate criteria",
             *[f"- [{'x' if passed else ' '}] {name}: {'PASS' if passed else 'FAIL'}. {ev}"
               for name, passed, ev in criteria], "",
             "## Problems, surprises, open questions", *([f"- {i}" for i in issues] or ["- None noted."]), "",
             "## Decisions needed from a human", *([f"- {d}" for d in decisions] or ["- None."]), "",
             "## Agent recommendation", f"**{rec}**", "",
             "Sign off with:", "```",
             f"acer signoff {stage} --config {ctx.cfg.path} --by \"NAME\" --decision approve|revise|stop --note \"...\"",
             "```"]
    ctx.write_text(stage, "gate_request.md", "\n".join(lines) + "\n")
    return ok


def _load_site_frames(ctx: RunContext, stage: str, sub: str) -> dict[str, pd.DataFrame]:
    d = ctx.dir / STAGES[stage] / sub
    return {s: pd.read_csv(d / f"{s}.csv") for s in ctx.cfg.site_ids}


# ============================================================== stage 01
def stage_01(ctx: RunContext):
    cfg = ctx.cfg
    q = cfg["question"]
    issues, inputs = [], []
    qfile = q.get("file")
    tbd = []
    if qfile:
        p = Path(qfile)
        inputs.append(p)
        if p.exists():
            spec = yaml.safe_load(p.read_text())
            ctx.write_text("01", "question.yaml", p.read_text())

            def walk(o, path=""):
                if isinstance(o, dict):
                    for k, v in o.items():
                        walk(v, f"{path}.{k}" if path else k)
                elif isinstance(o, list):
                    for i, v in enumerate(o):
                        walk(v, f"{path}[{i}]")
                elif o == "TBD":
                    tbd.append(path)
            walk(spec)
        else:
            issues.append(f"question.file {qfile} not found")
    else:
        issues.append("No filled templates/causal_question.yaml linked (question.file). "
                      "Fine for the demo; required for a real study.")
    summary = {k: q.get(k) for k in ("treatment", "outcome", "estimand", "scale", "negative_control_outcomes")}
    ctx.write_json("01", "estimand.json", summary)
    criteria = [
        ("Treatment and outcome named", bool(q.get("treatment") and q.get("outcome")), f"{q['treatment']} -> {q['outcome']}"),
        ("Estimand and scale named", q.get("estimand") in ("ATE", "ATT") and bool(q.get("scale")), f"{q.get('estimand')} on {q.get('scale')}"),
        ("No TBD fields in question file", not tbd, ", ".join(tbd[:10]) or "none"),
    ]
    ok = _gate_request(ctx, "01", ["Validated causal question and estimand from config/question file."],
                       [f"Estimand: {summary}"], criteria, issues,
                       ["PI confirms treatment strategies, time zero, comparator and estimand."])
    return inputs, {"auto_gate_passed": ok}


# ============================================================== stage 02
def stage_02(ctx: RunContext):
    cfg = ctx.cfg
    rows, inputs, issues = [], [], []
    for s in cfg["sites"]:
        p = Path(s["path"])
        inputs.append(p)
        if not p.exists():
            rows.append(dict(site=s["id"], path=str(p), exists=False))
            issues.append(f"{s['id']}: file not found at {p}")
            continue
        head = pd.read_csv(p, nrows=5)
        n = sum(1 for _ in p.open()) - 1
        rows.append(dict(site=s["id"], path=str(p), exists=True, n_rows=n, n_columns=head.shape[1],
                         columns=";".join(head.columns), data_source_card=s.get("card", "")))
        if not s.get("card"):
            issues.append(f"{s['id']}: no data-source card linked (sites[].card); use templates/data_source_card.md")
    inv = pd.DataFrame(rows)
    ctx.write_csv("02", "site_inventory.csv", inv)
    inv["declared_unavailable"] = [";".join(cfg.unavailable(s)) for s in inv["site"]]
    ctx.write_csv("02", "site_inventory.csv", inv)
    privacy = cfg["privacy"]
    pooling = cfg["governance"]["pooling"]
    criteria = [
        ("All site files present", bool(inv["exists"].all()), f"{int(inv['exists'].sum())}/{len(inv)} present"),
        ("Disclosure rule configured", "min_cell_size" in privacy, f"min_cell_size={privacy.get('min_cell_size')}"),
        ("Pooling mode recorded", pooling in ("row_level", "aggregates"), f"governance.pooling = {pooling}"),
    ]
    if any(cfg.unavailable(s) for s in cfg.site_ids):
        issues.append("Sites record different fields (see declared_unavailable). Discovery is federated "
                      "(aggregates only); estimation needs row-level pooling for imputation.")
    ok = _gate_request(ctx, "02", ["Inventoried site files (schema and row counts only; no row-level data read)."],
                       [f"{r['site']}: {r.get('n_rows', 'NA')} rows, {r.get('n_columns', 'NA')} columns" for r in rows],
                       criteria, issues,
                       ["Data stewards confirm approvals cover this question, and the pooling mode "
                        f"(governance.pooling = {pooling}): row_level lets harmonised rows be stacked for imputation."])
    return inputs, {"auto_gate_passed": ok}


# ============================================================== stage 03
def stage_03(ctx: RunContext):
    cfg = ctx.cfg
    frames, qc, logs, inputs, absent_issues = {}, [], [], [], []
    for s in cfg["sites"]:
        p = Path(s["path"])
        inputs.append(p)
        raw = pd.read_csv(p)
        h, log = harmonise(raw, s.get("mapping", {}) or {}, cfg.variables)
        frames[s["id"]] = h
        ctx.write_csv("03", f"harmonised/{s['id']}.csv", h)
        logs.append(f"## {s['id']}\n" + "\n".join(f"- {l}" for l in log))
        rep = quality_report(h, cfg.variables, s["id"])
        rep.insert(2, "recorded", [v not in cfg.unavailable(s["id"]) for v in rep["variable"]])
        qc.append(rep)
        absent = {v for v in cfg.variables if h[v].isna().all()}
        declared = set(cfg.unavailable(s["id"]))
        if absent - declared:
            absent_issues.append(f"{s['id']}: absent but not declared unavailable: {sorted(absent - declared)}")
        if declared - absent:
            absent_issues.append(f"{s['id']}: declared unavailable but present: {sorted(declared - absent)}")
    qc = pd.concat(qc, ignore_index=True)
    ctx.write_csv("03", "qc_summary.csv", qc)
    ctx.write_text("03", "mapping_log.md", "# Mapping log\n\n" + "\n\n".join(logs) + "\n")
    avail = pd.DataFrame({s: {v: v not in cfg.unavailable(s) for v in cfg.variables if cfg.variables[v].get("type") != "id"}
                          for s in cfg.site_ids})
    ctx.write_csv("03", "availability.csv", avail.rename_axis("variable").reset_index())
    bss = between_site_smd({s: f for s, f in frames.items()}, cfg.variables)
    bss = bss.dropna(subset=["smd_vs_rest"])
    ctx.write_csv("03", "between_site_smd.csv", bss)

    maxmiss = cfg["qc"]["max_missing"]
    rec = qc[qc["recorded"]]
    hi_miss = rec[rec["missing_frac"] > maxmiss]
    oor = rec[rec.get("out_of_range", pd.Series(0, index=rec.index)).fillna(0) > 0]
    big_shift = bss[bss["smd_vs_rest"].abs() > cfg["qc"]["max_smd_between_sites"]]
    any_missing = rec[(rec["missing_frac"] > 0)]
    issues = [f"{r.site}/{r.variable}: {r.missing_frac:.1%} missing" for r in any_missing.itertuples()]
    issues += [f"{r.site}/{r.variable}: |SMD vs other sites| = {abs(r.smd_vs_rest):.2f} "
               "(population difference or coding?)" for r in big_shift.itertuples()]
    issues += absent_issues
    nrec = avail.sum(axis=1)
    issues += [f"{v} is recorded at {int(k)} of {len(cfg.site_ids)} sites" for v, k in nrec.items() if k < len(cfg.site_ids)]
    full = [s for s in cfg.site_ids if all(avail[s])]
    criteria = [
        (f"No recorded variable > {maxmiss:.0%} missing", hi_miss.empty, f"{len(hi_miss)} variable-site pairs over threshold"),
        ("No out-of-range values", oor.empty, f"{len(oor)} variable-site pairs with out-of-range values"),
        ("Fields absent at each site match its declared `unavailable` list", not absent_issues,
         "; ".join(absent_issues) or "ok"),
        ("Every dictionary variable recorded at one or more sites", bool((nrec > 0).all()),
         ", ".join(nrec[nrec == 0].index) or "ok"),
    ]
    decisions = ["Data stewards approve the variable mappings in mapping_log.md and the availability matrix."]
    if not big_shift.empty:
        decisions.append("Explain large between-site differences (see between_site_smd.csv).")
    ok = _gate_request(ctx, "03", [f"Harmonised {len(frames)} sites to the variable dictionary; ran QC; "
                                   "built the field-availability matrix."],
                       [f"{s}: {len(f)} rows, {int(avail[s].sum())} of {len(avail)} fields recorded" for s, f in frames.items()]
                       + [f"Sites recording every field: {', '.join(full) or 'none'}"],
                       criteria, issues, decisions)
    return inputs, {"auto_gate_passed": ok}


# ============================================================== stage 04
def _impute_variables(cfg: Config) -> list[str]:
    """Variables carried into imputation: every recorded confounder plus treatment and outcome."""
    vs = [v for v, s in cfg.variables.items() if s.get("role") == "confounder"]
    return vs + [cfg.treatment, cfg.outcome]


def load_imputed(ctx: RunContext, m: int | None = None) -> list[pd.DataFrame]:
    """The stacked imputed datasets written at stage 04 (first ``m`` if given)."""
    p = ctx.dir / STAGES["04"] / "imputed" / "imputed.csv.gz"
    if not p.exists():
        raise GateError("No imputed data: stage 04 writes them only when governance.pooling is row_level")
    d = pd.read_csv(p)
    ks = sorted(d[IMP_COL].unique())[: m or None]
    return [d[d[IMP_COL] == k].reset_index(drop=True) for k in ks]


def site_view(imputed: list[pd.DataFrame], site: str) -> list[pd.DataFrame]:
    return [d[d[SITE_COL] == site].reset_index(drop=True) for d in imputed]


def stage_04(ctx: RunContext):
    cfg = ctx.cfg
    frames = _load_site_frames(ctx, "03", "harmonised")
    min_cell = cfg["privacy"]["min_cell_size"]
    flows, t1s, issues, checks, cohorts = [], [], [], [], {}
    for site, df in frames.items():
        avail = cfg.available(site)
        needed = [v for v in avail if cfg.variables[v].get("role") not in ("id", None)]
        coh, flow = build_cohort(df, cfg["cohort"]["inclusion"], needed, cfg["cohort"]["missing"],
                                 unavailable=cfg.unavailable(site))
        cohorts[site] = coh
        ctx.write_csv("04", f"cohort/{site}.csv", coh)
        for f in flow:
            flows.append(dict(site=site, step=f["step"], n=suppress(f["n"], min_cell)))
            if f["step"].startswith("not applied"):
                issues.append(f"{site}: {f['step']}: eligibility differs from other sites")
        dropped = flow[0]["n"] - flow[-1]["n"]
        if dropped / max(flow[0]["n"], 1) > 0.05:
            issues.append(f"{site}: {dropped} of {flow[0]['n']} records excluded (> 5%); human approval needed")
        covs = [v for v in avail if cfg.variables[v].get("tier") in (0, 1)]
        t1s.append(table1(coh, cfg.treatment, covs, cfg.variables, site, min_cell))
        a, y = coh[cfg.treatment], coh[cfg.outcome]
        cells = {"treated": int((a == 1).sum()), "control": int((a == 0).sum()),
                 "events_treated": int(y[a == 1].sum()), "events_control": int(y[a == 0].sum())}
        checks.append((site, cells))
    ctx.write_csv("04", "flow.csv", pd.DataFrame(flows))
    ctx.write_csv("04", "table1.csv", pd.concat(t1s, ignore_index=True))

    # multiple imputation of fields a site does not record (row-level pooling only)
    imp_cfg = cfg["cohort"]["imputation"]
    ivars = _impute_variables(cfg)
    miss = missingness(cohorts, ivars)
    ctx.write_csv("04", "missingness.csv", miss.rename_axis("variable").reset_index().round(4))
    pooled = cfg["governance"]["pooling"] == "row_level"
    if pooled:
        imps = impute(cohorts, ivars, cfg.variables, m=imp_cfg["m"], iterations=imp_cfg["iterations"],
                      seed=cfg["project"]["seed"], site_effects=imp_cfg["site_effects"])
        p = ctx.path("04", "imputed/imputed.csv.gz")
        pd.concat(imps, ignore_index=True).round(4).to_csv(p, index=False, compression="gzip")
        ctx.log_decision("04", f"Multiple imputation of site-missing fields (m={imp_cfg['m']})",
                         "no site records the whole adjustment set; assumes relationships transport across sites")
    ctx.write_text("04", "cohort_definition.md",
                   "# Cohort definition\n\nInclusion (applied in order; a rule on a field a site does not record "
                   "is not applied there):\n" +
                   "\n".join(f"- `{q}`" for q in cfg["cohort"]["inclusion"]) +
                   f"\n\nMissing data: {cfg['cohort']['missing']} on the fields each site records.\n\n"
                   f"Fields a site does not record: " +
                   (f"multiply imputed from the other sites (m = {imp_cfg['m']}, {imp_cfg['iterations']} "
                    f"chained-equation cycles, site effects: {imp_cfg['site_effects']}) on: {', '.join(ivars)}.\n"
                    if pooled else "not imputed (governance.pooling is not row_level).\n"))
    min_ev = cfg["cohort"]["min_events"]
    criteria = [
        (f"Each arm >= {min_cell} patients at every site",
         all(c["treated"] >= min_cell and c["control"] >= min_cell for _, c in checks), ""),
        (f">= {min_ev} outcome events per arm at every site",
         all(c["events_treated"] >= min_ev and c["events_control"] >= min_ev for _, c in checks), ""),
        ("No covariate measured after time zero (tiers 0-1 only in Table 1)", True,
         "enforced by variable dictionary tiers; clinical lead to confirm windows"),
        ("Site-missing fields imputed (row-level pooling approved at gate 02)", pooled,
         f"governance.pooling = {cfg['governance']['pooling']}"),
    ]
    results = [f"{s}: treated {suppress(c['treated'], min_cell)}, control {suppress(c['control'], min_cell)}, "
               f"events {suppress(c['events_treated'], min_cell)} / {suppress(c['events_control'], min_cell)}"
               for s, c in checks]
    if any(abs(float(r)) > 0.1 for r in pd.concat(t1s)["smd"] if r != ""):
        issues.append("Baseline imbalance (|SMD| > 0.1) present: expected under confounding; "
                      "adjustment must remove it (checked in stage 08).")
    ok = _gate_request(ctx, "04", ["Applied eligibility and missing-data rules; built flow and Table 1; "
                                   "multiply imputed fields that sites do not record."],
                       results, criteria, issues,
                       ["Clinical lead confirms cohort matches the target trial.",
                        "Methodologist accepts the imputation model and its transportability assumption."])
    return [ctx.dir / STAGES["03"] / "harmonised" / f"{s}.csv" for s in frames], {"auto_gate_passed": ok}


# ============================================================== stage 05
def stage_05(ctx: RunContext):
    cfg = ctx.cfg
    src = Path(cfg["dag"]["expert"])
    dag = CausalDAG.from_json(src)
    dag.treatment = dag.treatment or cfg.treatment
    dag.outcome = dag.outcome or cfg.outcome
    # fill tiers from dictionary when missing
    for n in dag.g.nodes:
        if dag.g.nodes[n].get("tier") is None and n in cfg.variables:
            dag.g.nodes[n]["tier"] = cfg.variables[n].get("tier")
    problems = dag.validate()
    dag.save(ctx.path("05", "expert_dag.json"))
    ctx.write_text("05", "expert_dag.dagitty", dag.to_dagitty() + "\n")
    implied = dag.implied_independencies()
    ctx.write_csv("05", "implied_independencies.csv",
                  pd.DataFrame([{**i, "given": ",".join(i["given"])} for i in implied]))
    no_rationale = [f"{u}->{v}" for u, v, a in dag.g.edges(data=True) if not a.get("rationale")]
    unknown = sorted(set(dag.observed) - set(cfg.variables)) if cfg.variables else []
    sap = cfg.get("sap")
    criteria = [
        ("DAG acyclic and respects tiers", not problems, "; ".join(problems) or "ok"),
        ("Every edge has a rationale", not no_rationale, ", ".join(no_rationale[:8]) or "ok"),
        ("Observed DAG nodes exist in the dictionary", not unknown, ", ".join(unknown) or "ok"),
        ("SAP linked and frozen", bool(sap and Path(sap).exists()), sap or "no `sap:` path in config"),
    ]
    issues = []
    latent = [n for n, a in dag.g.nodes(data=True) if a.get("latent")]
    if latent:
        issues.append(f"Latent (unmeasured) nodes declared: {latent}. Good practice; identification will avoid them.")
    if not (sap and Path(sap).exists()):
        issues.append("No SAP linked. Fill templates/analysis_plan.md and set `sap:` in the config before real use.")
    ok = _gate_request(ctx, "05", [f"Loaded expert DAG from {src}; validated; exported dagitty; derived "
                                   f"{len(implied)} testable implied independencies."],
                       [f"{dag.g.number_of_nodes()} nodes, {dag.g.number_of_edges()} edges"],
                       criteria, issues, ["PI and clinical lead approve every edge and the SAP."])
    return [src] + ([Path(sap)] if sap and Path(sap).exists() else []), {"auto_gate_passed": ok}


# ============================================================== stage 06
def stage_06(ctx: RunContext):
    if ctx.cfg["discovery"].get("method", "fci_overlap") == "pc":
        return _stage_06_pc(ctx)
    cfg = ctx.cfg
    dc = cfg["discovery"]
    frames = _load_site_frames(ctx, "04", "cohort")
    expert = CausalDAG.from_json(ctx.dir / STAGES["05"] / "expert_dag.json")
    variables = dc["variables"] or [v for v in expert.observed if v in cfg.variables]
    tiers = {v: cfg.variables.get(v, {}).get("tier", expert.tier(v)) for v in variables}
    tiers = {k: v for k, v in tiers.items() if v is not None}
    forb = [tuple(e) for e in dc["forbidden_edges"]]
    req = [tuple(e) for e in dc["required_edges"]]

    # 1. aggregates each site shares
    sums = [summarise_site(df, s, variables) for s, df in frames.items()]
    ctx.write_json("06", "site_summaries.json", [s.to_dict() for s in sums])
    cov = pair_coverage(sums, variables)
    ctx.write_csv("06", "coverage.csv", cov)
    untestable = cov[cov["n_sites_comeasured"] == 0]

    # 2. per-site FCI on each site's own variables
    for site, df in frames.items():
        ctx.write_json("06", f"graphs/{site}.json",
                       {"site": site, "edges": fci_site(df, variables, tiers, dc["alpha"], dc["max_cond_set"])})

    # 3. combined FCI over the union, full data and federated subsamples
    full = fci_overlap(sums, variables, tiers, dc["alpha"], dc["max_cond_set"], forb, req)
    ctx.write_json("06", "graph_combined.json", {"nodes": variables, "edges": full})
    rng = np.random.default_rng(cfg["project"]["seed"])
    stab = bootstrap_fci_overlap(frames, variables, tiers, dc["alpha"], dc["max_cond_set"], dc["bootstrap"],
                                 dc["bootstrap_fraction"], rng, forb, req)
    ctx.write_csv("06", "edge_stability.csv", stab.round(3))
    cons = consensus_overlap(stab, cov, dc["edge_freq_threshold"])
    ctx.write_csv("06", "consensus_edges.csv", cons.round(3))
    ctx.write_json("06", "graph_consensus.json", {"nodes": variables, "edges": [
        {"a": r.a, "b": r.b, "type": {"->": "->", "<-": "<-", "<->": "<->", "--": "--"}[r.orientation],
         "freq": round(float(r.mean_freq_adj), 3), "testable": bool(r.testable)}
        for r in cons[cons["consensus"]].itertuples()]})

    # 4. comparison with the expert DAG and proposals
    comp = compare_overlap(cons, expert, variables, cov, sums)
    ctx.write_csv("06", "dag_comparison.csv", comp)
    pooled_rows = cfg["governance"]["pooling"] == "row_level"
    imp_test = load_imputed(ctx, cfg["sensitivity"]["imputations"]) if pooled_rows else None
    edits = propose_edits_overlap(comp, tiers, cfg.treatment, cfg.outcome, imp_test, dc["alpha"])
    ctx.write_csv("06", "proposed_edits.csv", edits)
    implied = [i for i in expert.implied_independencies(max_cond=dc["max_cond_set"] + 3)
               if i["x"] in variables and i["y"] in variables and set(i["given"]) <= set(variables)]
    ci = test_implied(sums, implied)
    ctx.write_csv("06", "ci_tests.csv", ci.round(5))
    rejected = ci[ci["p_holm"] < 0.05]

    # 5. exploratory cross-checks on one imputed stacked dataset
    xc = pd.DataFrame()
    if dc.get("cross_checks") and pooled_rows:
        imp0 = imp_test[0]
        cols = [v for v in variables if v in imp0.columns]
        xc = run_cross_checks(imp0[cols], dc["cross_checks"], dc["cross_check_rows"], cfg["project"]["seed"],
                              cons[cons["consensus"]])
        ctx.write_csv("06", "cross_checks.csv", xc)

    lines = ["# Discovery vs expert DAG", "",
             f"Variables: {', '.join(variables)}",
             f"Algorithm: causal-learn FCI over the union of variables with the federated overlap Fisher-z test "
             f"(alpha={dc['alpha']}, max conditioning set {dc['max_cond_set']}); {dc['bootstrap']} federated "
             f"subsamples of {dc['bootstrap_fraction']:.0%}; edge kept if found in >= {dc['edge_freq_threshold']:.0%}.",
             "", "## Coverage", "",
             f"Pairs recorded together at no site (untestable; only the expert DAG can settle them): {len(untestable)}"
             + (": " + ", ".join(f"{r.a}–{r.b}" for r in untestable.itertuples()) if len(untestable) else ""),
             "", "## Summary", ""]
    arrow = {"->": "→", "<-": "←", "<->": "↔", "--": "–", "none": "·"}
    for verdict in ("agree", "data only", "expert only", "orientation conflict", HIDDEN, "untestable"):
        sub = comp[comp["verdict"] == verdict]
        lines.append(f"- **{verdict}**: {len(sub)}" + (": " + ", ".join(
            f"{r.a}{arrow[r.data if r.data != 'none' else r.expert]}{r.b}" for r in sub.itertuples()) if len(sub) else ""))
    lines += ["", f"Implied independencies of the expert DAG: {len(ci)}; testable at some site: "
              f"{int(ci['testable'].sum())}; rejected after Holm correction: {len(rejected)}."]
    for r in rejected.itertuples():
        lines.append(f"  - {r.x} ⫫ {r.y} | {r.given or '∅'} rejected (p_holm={r.p_holm:.2g}; sites {r.sites})")
    if len(xc):
        lines += ["", "## Exploratory cross-checks (one imputed dataset)", "",
                  *[f"- {r.method}: {r.n_edges} edges; skeleton agreement with FCI consensus "
                    f"(Jaccard) {r.jaccard_vs_fci:.2f}" for r in xc.itertuples()]]
    ctx.write_text("06", "dag_comparison.md", "\n".join(lines) + "\n")

    high = edits[edits["priority"] == "high"]
    criteria = [("Every site summarised (aggregates only)", len(sums) == len(frames), f"{len(sums)} sites"),
                ("Combined graph non-empty", bool(cons["consensus"].any()) if not cons.empty else False,
                 f"{int(cons['consensus'].sum()) if not cons.empty else 0} edges at >= threshold")]
    issues = [f"HIGH PRIORITY: proposed {r.action} {r['from']}{'↔' if r.action == 'add_latent' else '→'}{r.to} touches treatment/outcome ({r.evidence})"
              for _, r in high.iterrows()]
    hidden = comp[comp["verdict"] == HIDDEN]
    if len(hidden):
        issues.append(f"{len(hidden)} possible hidden common causes: "
                      + ", ".join(f"{r.a} ↔ {r.b}" for r in hidden.itertuples())
                      + ". Each needs an accept or reject decision (action add_latent in proposed_edits.csv).")
    ty = comp[(comp["a"].isin([cfg.treatment, cfg.outcome])) & (comp["b"].isin([cfg.treatment, cfg.outcome]))]
    for r in ty[(ty["freq_bidirected"] > 0) & (ty["verdict"] != HIDDEN)].itertuples():
        issues.append(f"Treatment and outcome are joined by ↔ in {r.freq_bidirected:.0%} of subsamples: "
                      "discuss whether an unmeasured confounder is likely.")
    if len(untestable):
        issues.append(f"{len(untestable)} variable pairs are recorded together at no site; any edge between them "
                      "is retained by the algorithm and must be judged from background knowledge.")
    if len(rejected):
        issues.append(f"{len(rejected)} independencies implied by the expert DAG are rejected by the data (see ci_tests.csv).")
    decisions = [f"Fill the `decision` column (accept/reject) and `reason` for all {len(edits)} rows of "
                 "proposed_edits.csv, then sign off. Stage 07 builds the working DAG from these decisions."] if len(edits) else []
    ok = _gate_request(ctx, "06", ["Shared per-site correlation summaries; per-site FCI; combined FCI over the union "
                                   "of variables with federated subsampling; compared with expert DAG; tested implied "
                                   "independencies where data allow" + ("; exploratory cross-checks." if len(xc) else ".")],
                       [f"{int(cons['consensus'].sum())} edges at >= threshold", f"{len(untestable)} untestable pairs",
                        f"{len(edits)} proposed edits ({len(high)} high priority)"],
                       criteria, issues, decisions)
    return ([ctx.dir / STAGES["04"] / "cohort" / f"{s}.csv" for s in frames],
            {"auto_gate_passed": ok and edits.empty, "criteria_passed": ok,
             "pending": "edit decisions pending" if len(edits) else ""})


def demo_decide_edits(ctx: RunContext) -> None:
    """Demo-only rule for gate 06. Accept an 'add' edit only when it is found in >= 80% of subsamples AND
    the data could test (and rejected) the separation the expert DAG implies; reject everything else.
    Removal is never auto-accepted (omitting an edge is the stronger assumption)."""
    p = ctx.dir / STAGES["06"] / "proposed_edits.csv"
    if not p.exists():
        return
    e = pd.read_csv(p, dtype=str).fillna("")
    for i, r in e.iterrows():
        if r["decision"]:
            continue
        if "freq" in e.columns:
            alpha = ctx.cfg["discovery"]["alpha"]
            federated = str(r["sepset_testable"]).lower() == "true"
            mi_p = float(r.get("mi_test_p") or "nan")
            accept = (r["action"] == "add" and float(r["freq"] or 0) >= 0.8 and (federated or mi_p < alpha))
            why = ("demo rule: add-edit found in >= 80% of subsamples and the expert's separation is rejected "
                   + ("by a federated test" if federated else "on the imputed data (model-based)")
                   if accept else "demo rule: not auto-accepted")
        else:
            freq = float(r["evidence"].split("mean bootstrap freq ")[-1]) if "mean bootstrap freq" in r["evidence"] else 0
            accept = r["action"] == "add" and "consensus in 100%" in r["evidence"] and freq >= 0.8
            why = "demo rule: add-edit supported at all sites" if accept else "demo rule: not auto-accepted"
        e.loc[i, ["decision", "decided_by", "reason"]] = ["accept" if accept else "reject", DEMO_SIGNER, why]
    e.to_csv(p, index=False)


def _stage_06_pc(ctx: RunContext):
    """Fallback: ACER PC per site (only meaningful when every site records every discovery variable)."""
    cfg = ctx.cfg
    dc = cfg["discovery"]
    frames = _load_site_frames(ctx, "04", "cohort")
    expert = CausalDAG.from_json(ctx.dir / STAGES["05"] / "expert_dag.json")
    variables = dc["variables"] or [v for v in expert.observed if v in frames[cfg.site_ids[0]].columns]
    tiers = {v: cfg.variables.get(v, {}).get("tier", expert.tier(v)) for v in variables}
    tiers = {k: v for k, v in tiers.items() if v is not None}
    bk = Background(tiers=tiers, forbidden={tuple(e) for e in dc["forbidden_edges"]},
                    required={tuple(e) for e in dc["required_edges"]})
    rng = np.random.default_rng(cfg["project"]["seed"])
    stabs = []
    for site, df in frames.items():
        d = df[variables].astype(float)
        g = pc(d, alpha=dc["alpha"], max_cond=dc["max_cond_set"], background=bk)
        ctx.write_json("06", f"graphs/{site}.json", g.to_dict())
        st = bootstrap_pc(d, bk, dc["alpha"], dc["max_cond_set"], dc["bootstrap"], dc["bootstrap_fraction"], rng)
        st.insert(0, "site", site)
        stabs.append(st)
    stab = pd.concat(stabs, ignore_index=True)
    ctx.write_csv("06", "edge_stability.csv", stab.round(3))
    cons = consensus(stab, len(frames), dc["edge_freq_threshold"], dc.get("consensus_threshold", 0.6))
    ctx.write_csv("06", "consensus_edges.csv", cons.round(3))
    ctx.write_json("06", "graph_consensus.json", pdag_from_consensus(cons, variables).to_dict())

    # pooled discovery with site indicator(s) as exogenous context nodes
    mech_shift = []
    if dc.get("pooled_with_site_node") and len(frames) > 1:
        pooled = pd.concat([f[variables].assign(_site=s) for s, f in frames.items()], ignore_index=True)
        dummies = pd.get_dummies(pooled.pop("_site"), prefix="site", drop_first=True, dtype=float)
        pooled = pd.concat([pooled.astype(float), dummies], axis=1)
        ctx_nodes = list(dummies.columns)
        bk2 = Background(tiers={**tiers, **{c: -1 for c in ctx_nodes}}, forbidden=bk.forbidden,
                         required=bk.required,
                         no_adjacency={frozenset((a, b)) for i, a in enumerate(ctx_nodes) for b in ctx_nodes[i + 1:]})
        gp = pc(pooled, alpha=dc["alpha"], max_cond=dc["max_cond_set"], background=bk2)
        ctx.write_json("06", "graph_pooled_site_node.json", gp.to_dict())
        mech_shift = sorted({v for u, v in gp.directed if u in ctx_nodes} |
                            {next(iter(e - {c})) for e in gp.undirected for c in ctx_nodes if c in e})

    comp = compare_with_expert(cons, expert, variables)
    ctx.write_csv("06", "dag_comparison.csv", comp)
    edits = propose_edits(comp, expert, tiers, cfg.treatment, cfg.outcome)
    ctx.write_csv("06", "proposed_edits.csv", edits)
    implied = [i for i in expert.implied_independencies(max_cond=dc["max_cond_set"] + 3)
               if i["x"] in variables and i["y"] in variables and set(i["given"]) <= set(variables)]
    ci = check_implied_independencies({s: f[variables] for s, f in frames.items()}, implied)
    ctx.write_csv("06", "ci_tests.csv", ci)
    rejected = ci[ci["p_holm"] < 0.05] if not ci.empty else ci

    lines = ["# Discovery vs expert DAG", "",
             f"Variables: {', '.join(variables)}", f"Algorithm: tiered PC-stable, Fisher-z, alpha={dc['alpha']}, "
             f"max conditioning set {dc['max_cond_set']}, {dc['bootstrap']} subsamples of {dc['bootstrap_fraction']:.0%} per site.",
             "", "## Summary", ""]
    for verdict in ("agree", "data only", "expert only", "orientation conflict"):
        sub = comp[comp["verdict"] == verdict] if not comp.empty else comp
        lines.append(f"- **{verdict}**: {len(sub)}" + (": " + ", ".join(f"{r.a}{'→' if r.expert=='->' or r.data=='->' else '←' if '<-' in (r.expert, r.data) else '–'}{r.b}" for r in sub.itertuples()) if len(sub) else ""))
    lines += ["", f"Implied independencies tested: {len(ci)}; rejected after Holm correction: {len(rejected)}."]
    for r in rejected.itertuples() if len(rejected) else []:
        lines.append(f"  - {r.x} ⫫ {r.y} | {r.given or '∅'} rejected (p_holm={r.p_holm})")
    if mech_shift:
        lines += ["", f"Pooled analysis with site node: mechanisms/distributions that differ by site: {', '.join(mech_shift)}."]
    ctx.write_text("06", "dag_comparison.md", "\n".join(lines) + "\n")

    high = edits[edits["priority"] == "high"] if not edits.empty else edits
    criteria = [("Discovery ran at every site", len(stabs) == len(frames), f"{len(frames)} sites"),
                ("Consensus graph non-empty", bool(cons["consensus"].any()) if not cons.empty else False,
                 f"{int(cons['consensus'].sum()) if not cons.empty else 0} consensus edges")]
    issues = [f"HIGH PRIORITY: proposed {r.action} {r['from']}→{r.to} touches treatment/outcome ({r.evidence})"
              for _, r in high.iterrows()]
    if len(rejected):
        issues.append(f"{len(rejected)} independencies implied by the expert DAG are rejected by the data (see ci_tests.csv).")
    decisions = [f"Fill the `decision` column (accept/reject) and `reason` for all {len(edits)} rows of "
                 "proposed_edits.csv, then sign off. Stage 07 builds the working DAG from these decisions."] if len(edits) else []
    ok = _gate_request(ctx, "06", ["Per-site discovery with bootstrap; consensus; pooled site-node analysis; "
                                   "compared with expert DAG; tested implied independencies."],
                       [f"{int(cons['consensus'].sum())} consensus edges", f"{len(edits)} proposed edits ({len(high)} high priority)"],
                       criteria, issues, decisions)
    return ([ctx.dir / STAGES["04"] / "cohort" / f"{s}.csv" for s in frames],
            {"auto_gate_passed": ok and edits.empty, "criteria_passed": ok,
             "pending": "edit decisions pending" if len(edits) else ""})


# ============================================================== stage 07
def build_working_dag(ctx: RunContext) -> tuple[CausalDAG, list[str]]:
    expert = CausalDAG.from_json(ctx.dir / STAGES["05"] / "expert_dag.json")
    p = ctx.dir / STAGES["06"] / "proposed_edits.csv"
    applied = []
    if p.exists():
        e = pd.read_csv(p, dtype=str).fillna("")
        undecided = e[~e["decision"].str.lower().isin(["accept", "reject"])]
        if len(undecided):
            raise GateError(f"{len(undecided)} proposed edits in {p} have no accept/reject decision")
        for _, r in e[e["decision"].str.lower() == "accept"].iterrows():
            u, v = r["from"], r["to"]
            if r["action"] == "add":
                expert.g.add_edge(u, v, rationale=f"added at gate 06: {r['reason']}")
            elif r["action"] == "remove":
                expert.g.remove_edge(u, v)
            elif r["action"] == "reverse":
                expert.g.remove_edge(u, v)
                expert.g.add_edge(v, u, rationale=f"reversed at gate 06: {r['reason']}")
            elif r["action"] == "add_latent":
                node = "hidden_" + "_".join(sorted((u, v)))
                tiers = [t for t in (expert.tier(u), expert.tier(v)) if t is not None]
                expert.g.add_node(node, latent=True, role="unmeasured", tier=min(tiers, default=0))
                for x in (u, v):
                    expert.g.add_edge(node, x, rationale=f"unmeasured common cause added at gate 06: {r['reason']}")
            else:
                raise GateError(f"Unknown action {r['action']!r} in {p} (use add, remove, reverse or add_latent)")
            applied.append(f"{r['action']} {u}->{v} ({r['decided_by']}: {r['reason']})")
            ctx.log_decision("07", f"DAG edit {r['action']} {u}->{v}", r["reason"], r["decided_by"])
    expert.name = "working DAG (expert + accepted edits)"
    return expert, applied


def _choose_adjustment(dag: CausalDAG, spec) -> tuple[list[str], str]:
    if isinstance(spec, list):
        return sorted(spec), "explicit list from config"
    if spec == "optimal":
        o = dag.optimal_adjustment_set()
        if o is not None:
            return sorted(o), "optimal (O-set, Henckel et al. 2022)"
        spec = "minimal"
    if spec == "minimal":
        sets = dag.minimal_adjustment_sets()
        if not sets:
            return [], "NOT IDENTIFIED by back-door"
        return sorted(min(sets, key=len)), "smallest minimal set"
    if spec == "all_pretreatment":
        return sorted(dag.all_pretreatment()), "all observed pre-treatment ancestors of outcome (excl. instruments)"
    raise ValueError(f"Unknown identification.adjustment '{spec}'")


def dowhy_backdoor(dag: CausalDAG, data: pd.DataFrame) -> dict:
    """Cross-check identification with DoWhy: its back-door set for the same graph.
    Nodes absent from ``data`` (latent, or not recorded) are treated by DoWhy as unobserved."""
    import logging

    logging.getLogger("dowhy").setLevel(logging.ERROR)
    from dowhy import CausalModel

    g = dag.g.copy()
    for n, a in list(g.nodes(data=True)):
        g.nodes[n].clear()
    cols = [n for n in g.nodes if n in data.columns]
    model = CausalModel(data=data[cols], treatment=dag.treatment, outcome=dag.outcome, graph=g)
    est = model.identify_effect(proceed_when_unidentifiable=False)
    bd = sorted(est.get_backdoor_variables() or [])
    return {"dowhy_backdoor_set": bd, "dowhy_set_valid_under_acer": dag.is_valid_adjustment(bd)}


def stage_07(ctx: RunContext):
    cfg = ctx.cfg
    work, applied = build_working_dag(ctx)
    problems = work.validate()
    work.save(ctx.path("07", "working_dag.json"))
    ctx.write_text("07", "working_dag.dagitty", work.to_dagitty() + "\n")
    expert = CausalDAG.from_json(ctx.dir / STAGES["05"] / "expert_dag.json")
    spec = cfg["identification"]["adjustment"]
    adj, how = _choose_adjustment(work, spec)
    identified = work.is_valid_adjustment(adj)
    adj_expert, _ = _choose_adjustment(expert, spec)
    minimal = [sorted(s) for s in work.minimal_adjustment_sets()]
    paths = work.blocked_paths_report(adj)
    recorded = {s: [v for v in adj if v in cfg.available(s)] for s in cfg.site_ids}
    ident = {"treatment": cfg.treatment, "outcome": cfg.outcome, "estimand": cfg["question"]["estimand"],
             "method": "back-door adjustment", "adjustment_set": adj, "how_chosen": how,
             "valid_under_working_dag": identified, "minimal_sets": minimal,
             "adjustment_set_expert_dag": adj_expert,
             "expert_set_valid_under_working_dag": work.is_valid_adjustment(adj_expert),
             "dag_edits_applied": applied,
             "adjustment_recorded_by_site": recorded,
             "sites_recording_full_set": [s for s, r in recorded.items() if len(r) == len(adj)]}
    pooled_rows = cfg["governance"]["pooling"] == "row_level"
    imputed = load_imputed(ctx, 1) if pooled_rows else None
    try:
        data = imputed[0] if imputed else _load_site_frames(ctx, "04", "cohort")[cfg.site_ids[0]]
        ident.update(dowhy_backdoor(work, data))
    except Exception as exc:   # DoWhy is a cross-check; its absence must not stop the stage
        ident.update({"dowhy_backdoor_set": None, "dowhy_error": f"{type(exc).__name__}: {exc}"})
    ctx.write_json("07", "identification.json", ident)
    ctx.write_csv("07", "paths.csv", pd.DataFrame(paths))

    # positivity per site, on the first imputed dataset (or own data if the site records the whole set)
    trim = cfg["identification"]["trim"]
    rows = []
    for site in cfg.site_ids:
        df = site_view(imputed, site)[0] if imputed else _load_site_frames(ctx, "04", "cohort")[site]
        if not set(adj) <= set(df.dropna(axis=1, how="all").columns):
            continue
        e = propensity(df, cfg.treatment, adj, cfg["estimation"]["learner"], cfg["project"]["seed"])
        a = df[cfg.treatment].to_numpy()
        w = np.where(a == 1, 1 / np.clip(e, 1e-6, 1), 1 / np.clip(1 - e, 1e-6, 1))
        ess = lambda ww: float(ww.sum() ** 2 / (ww ** 2).sum())
        rows.append(dict(site=site, n=len(df), ps_min_treated=e[a == 1].min(), ps_max_control=e[a == 0].max(),
                         ps_p01=np.quantile(e, 0.01), ps_p99=np.quantile(e, 0.99),
                         frac_outside_trim=float(((e < trim) | (e > 1 - trim)).mean()),
                         ess_treated=ess(w[a == 1]), ess_control=ess(w[a == 0]),
                         max_weight=float(w.max())))
    pos = pd.DataFrame(rows).round(4)
    ctx.write_csv("07", "positivity.csv", pos)
    md = ["# Identification", "", f"Adjustment set ({how}): **{', '.join(adj) or '∅'}**",
          f"Valid under working DAG: **{identified}**", "",
          f"Minimal adjustment sets: {minimal}",
          f"Set from expert DAG (before discovery edits): {adj_expert} "
          f"(valid under working DAG: {ident['expert_set_valid_under_working_dag']})",
          f"DoWhy back-door set (cross-check): {ident.get('dowhy_backdoor_set')}", "",
          "## Which sites record the adjustment set", "",
          *[f"- {s}: {', '.join(r) or '∅'}" + (" (complete)" if len(r) == len(adj) else
                                                 f" (missing {', '.join(sorted(set(adj) - set(r)))})")
            for s, r in recorded.items()], "",
          "## DAG edits applied", *([f"- {a}" for a in applied] or ["- none"]), "",
          "## Paths between treatment and outcome", "", "| path | causal | open given set |", "|---|---|---|",
          *[f"| {p['path']} | {p['causal']} | {p['open']} |" for p in paths], "",
          "## Positivity" + (" (first imputed dataset)" if imputed else ""), "", _md(pos)]
    ctx.write_text("07", "identification.md", "\n".join(md) + "\n")
    bad_pos = pos[pos["frac_outside_trim"] > 0.05] if len(pos) else pos
    estimable = pooled_rows or bool(ident["sites_recording_full_set"])
    criteria = [("Working DAG valid", not problems, "; ".join(problems) or "ok"),
                ("Effect identified by back-door adjustment", identified, how),
                ("Adjustment set available for estimation (recorded, or imputable under row-level pooling)",
                 estimable, f"sites recording the full set: {ident['sites_recording_full_set'] or 'none'}"),
                ("Positivity adequate (<5% outside trim bounds at every site)", len(pos) > 0 and bad_pos.empty,
                 f"max fraction outside = {pos['frac_outside_trim'].max():.3f}" if len(pos) else "not computed")]
    issues = []
    if adj_expert != adj:
        issues.append(f"Adjustment set changed because of discovery edits: expert {adj_expert} -> working {adj}. "
                      "Stage 09 re-estimates with the expert set as a sensitivity analysis.")
    if not ident["sites_recording_full_set"]:
        issues.append("No site records the whole adjustment set: every estimate depends on imputed values "
                      "and on the transportability assumption.")
    if ident.get("dowhy_backdoor_set") is not None and not ident.get("dowhy_set_valid_under_acer", True):
        issues.append(f"DoWhy's back-door set {ident['dowhy_backdoor_set']} is not valid under ACER's check: investigate.")
    ok = _gate_request(ctx, "07", ["Built working DAG from gate-06 decisions; computed adjustment sets; "
                                   "cross-checked with DoWhy; checked positivity."],
                       [f"Adjustment set: {adj}", f"DoWhy back-door set: {ident.get('dowhy_backdoor_set')}",
                        *[f"{r.site}: ESS treated {r.ess_treated:.0f}, control {r.ess_control:.0f}, "
                          f"max weight {r.max_weight:.1f}" for r in pos.itertuples()]],
                       criteria, issues, ["Methodologist approves the adjustment set and positivity handling."])
    return [ctx.dir / STAGES["06"] / "proposed_edits.csv"], {"auto_gate_passed": ok}


# ============================================================== stage 08
def _est_kwargs(cfg: Config) -> dict:
    e = cfg["estimation"]
    return dict(learner=e["learner"], estimand=cfg["question"]["estimand"], folds=e["folds"],
                seed=cfg["project"]["seed"], trim=cfg["identification"]["trim"],
                n_boot=e.get("gcomp_boot_mi", 20))


def _site_estimates(name, imputed, cfg, adj, sites, kw):
    """MI estimate per site, then random-effects pooling; returns (rows, pooled dict)."""
    rows = []
    for site in sites:
        r = estimate_mi(name, site_view(imputed, site), cfg.treatment, cfg.outcome, adj, **kw)
        rows.append({"site": site, **r})
    pooled = random_effects([r["estimate"] for r in rows], [r["se"] for r in rows], [r["site"] for r in rows])
    return rows, pooled


def stage_08(ctx: RunContext):
    cfg = ctx.cfg
    ident = ctx.read_json("07", "identification.json")
    adj = ident["adjustment_set"]
    kw = _est_kwargs(cfg)
    names = [cfg["estimation"]["primary"]] + [s for s in cfg["estimation"]["secondary"]
                                             if s != cfg["estimation"]["primary"]]
    if cfg["governance"]["pooling"] != "row_level":
        raise GateError("Estimation with sites that miss confounders needs row-level pooling for imputation "
                        "(governance.pooling: row_level, approved at gate 02).")
    imputed = load_imputed(ctx)
    rows, pooled = [], {}
    for nm in names:
        r, p = _site_estimates(nm, imputed, cfg, adj, cfg.site_ids, kw)
        rows += [{**x, "primary": nm == names[0]} for x in r]
        pooled[nm] = p
    # stacked analysis: all sites together, site indicators as covariates
    dummies = [pd.get_dummies(d[SITE_COL], prefix="site", drop_first=True, dtype=float) for d in imputed]
    stacked = [pd.concat([d, s], axis=1) for d, s in zip(imputed, dummies)]
    st = estimate_mi(names[0], stacked, cfg.treatment, cfg.outcome, adj + list(dummies[0].columns), **kw)
    pooled["stacked_" + names[0]] = {**{k: st[k] for k in ("estimate", "se", "ci_low", "ci_high", "fmi", "m")},
                                     "method": "stacked imputed data with site indicators"}
    est = pd.DataFrame(rows)
    cols = ["site", "primary", "estimator", "estimand", "scale", "estimate", "se", "ci_low", "ci_high", "fmi",
            "m", "n", "n_treated", "mean_y1", "mean_y0", "note"]
    est = est[cols]
    ctx.write_csv("08", "estimates_by_site.csv", est)

    bal = []
    for site in cfg.site_ids:
        for d in site_view(imputed, site)[:5]:
            w = weights(d, cfg.treatment, adj, kw["learner"], kw["estimand"], kw["seed"], kw["trim"])
            a = d[cfg.treatment].to_numpy() == 1
            for v in adj:
                bal.append(dict(site=site, variable=v, smd_unweighted=smd(d.loc[a, v], d.loc[~a, v]),
                                smd_weighted=smd(d.loc[a, v], d.loc[~a, v], w[a], w[~a])))
    balance = pd.DataFrame(bal).groupby(["site", "variable"], as_index=False).mean().round(4)
    balance["recorded_at_site"] = [v in cfg.available(s) for s, v in zip(balance.site, balance.variable)]
    ctx.write_csv("08", "balance.csv", balance)
    ctx.write_json("08", "pooled.json", pooled)
    prim = pooled[names[0]]
    imbalanced = balance[balance["smd_weighted"].abs() > 0.1]
    spread = est.groupby("site")["estimate"].agg(lambda s: s.max() - s.min())
    pse = est[est.primary].set_index("site")["se"]
    disagree = [s for s in spread.index if spread[s] > 2 * pse[s]]
    pr = est[est.primary]
    criteria = [("Primary estimator matches SAP/config", True, names[0]),
                ("Weighted balance |SMD| < 0.1 (mean over imputations)", imbalanced.empty,
                 f"{len(imbalanced)} variable-site pairs imbalanced"),
                ("Estimators agree within 2 SE at every site", not disagree, ", ".join(disagree) or "ok")]
    issues = []
    if prim["I2"] > 0.5:
        issues.append(f"Substantial between-site heterogeneity (I² = {prim['I2']:.0%}). Discuss before pooling.")
    hi_fmi = pr[pr["fmi"] > 0.3]
    issues += [f"{r.site}: fraction of missing information {r.fmi:.2f}: the estimate leans heavily on imputed values"
               for r in hi_fmi.itertuples()]
    res = [f"{r.site} {r.estimator}: {r.estimate:+.4f} (95% CI {r.ci_low:+.4f} to {r.ci_high:+.4f}); FMI {r.fmi:.2f}"
           for r in pr.itertuples()]
    res.append(f"Pooled ({names[0]}, random effects): {prim['estimate']:+.4f} (95% CI {prim['ci_low']:+.4f} to "
               f"{prim['ci_high']:+.4f}); I² = {prim['I2']:.0%}, τ² = {prim['tau2']:.2e}")
    res.append(f"Stacked ({names[0]}, site indicators): {st['estimate']:+.4f} (95% CI {st['ci_low']:+.4f} to "
               f"{st['ci_high']:+.4f})")
    ok = _gate_request(ctx, "08", [f"Estimated {cfg['question']['estimand']} at each site with {', '.join(names)} on "
                                   f"{len(imputed)} imputed datasets (Rubin's rules); checked balance; pooled by "
                                   "random-effects meta-analysis and on the stacked data."],
                       res, criteria, issues, ["PI reviews estimates, heterogeneity and reliance on imputation."])
    return [ctx.dir / STAGES["07"] / "identification.json"], {"auto_gate_passed": ok}


# ============================================================== stage 09
def dowhy_refuters(data: pd.DataFrame, treatment: str, outcome: str, adj: list[str], seed: int, reps: int) -> pd.DataFrame:
    """DoWhy refuters on one imputed stacked dataset (linear-regression estimator, risk-difference scale)."""
    import logging

    logging.getLogger("dowhy").setLevel(logging.ERROR)
    from dowhy import CausalModel

    model = CausalModel(data=data[adj + [treatment, outcome]], treatment=treatment, outcome=outcome,
                        common_causes=adj)
    ie = model.identify_effect(proceed_when_unidentifiable=True)
    est = model.estimate_effect(ie, method_name="backdoor.linear_regression")
    rows = []
    for name, kw in [("placebo_treatment_refuter", {"placebo_type": "permute"}),
                     ("random_common_cause", {}), ("data_subset_refuter", {"subset_fraction": 0.8})]:
        r = model.refute_estimate(ie, est, method_name=name, num_simulations=reps, random_seed=seed, **kw)
        p = (r.refutation_result or {}).get("p_value") if isinstance(r.refutation_result, dict) else None
        expected = 0.0 if name.startswith("placebo") else float(est.value)
        tol = max(0.1 * abs(float(est.value)), 1e-3)
        rows.append(dict(refuter=name, estimate=float(est.value), new_effect=float(r.new_effect),
                         expected=expected, p_value=p, passed=bool(abs(float(r.new_effect) - expected) <= tol)))
    return pd.DataFrame(rows)


def stage_09(ctx: RunContext):
    cfg = ctx.cfg
    sc = cfg["sensitivity"]
    ident = ctx.read_json("07", "identification.json")
    adj = ident["adjustment_set"]
    frames = _load_site_frames(ctx, "04", "cohort")
    est = pd.read_csv(ctx.dir / STAGES["08"] / "estimates_by_site.csv")
    pooled = ctx.read_json("08", "pooled.json")
    primary = cfg["estimation"]["primary"]
    kw = _est_kwargs(cfg)
    imputed = load_imputed(ctx, sc["imputations"])
    rows = []

    # 1. E-values (per site and pooled)
    prim = est[est["estimator"] == primary]
    for r in prim.itertuples():
        if r.scale == "risk_difference":
            ev = e_values_from_rd(r.estimate, r.ci_low, r.ci_high, r.mean_y0)
        else:
            ev = e_values_from_md(r.estimate, r.ci_low, r.ci_high, imputed[0][cfg.outcome].std())
        rows.append(dict(analysis="e_value", site=r.site, **{k: v for k, v in ev.items() if k != "note"}))
    p = pooled[primary]
    p0 = float(np.average(prim["mean_y0"], weights=prim["n"]))
    if prim["scale"].iloc[0] == "risk_difference":
        ev = e_values_from_rd(p["estimate"], p["ci_low"], p["ci_high"], p0)
        rows.append(dict(analysis="e_value", site="pooled", **{k: v for k, v in ev.items() if k != "note"}))
    ev_df = pd.DataFrame(rows)

    # 2. Negative-control outcomes, at the sites that record them (imputed covariates)
    nco_rows = []
    for nco in cfg["question"].get("negative_control_outcomes", []) or []:
        for site, df in frames.items():
            if nco not in cfg.available(site):
                continue
            sv = [d.assign(**{nco: df[nco].to_numpy()}) for d in site_view(imputed, site)]
            r = estimate_mi(primary, sv, cfg.treatment, nco, adj, **kw)
            nco_rows.append(dict(outcome=nco, site=site, estimate=r["estimate"], ci_low=r["ci_low"],
                                 ci_high=r["ci_high"], passed=bool(r["ci_low"] <= 0 <= r["ci_high"])))
    nco_df = pd.DataFrame(nco_rows, columns=["outcome", "site", "estimate", "ci_low", "ci_high", "passed"])

    # 3. Refuters per site (ACER, first imputed dataset)
    ref = []
    for site in cfg.site_ids:
        df = site_view(imputed, site)[0]
        orig = float(prim.set_index("site").loc[site, "estimate"])
        rf = refute(df, cfg.treatment, cfg.outcome, adj, kw | {"name": primary}, orig,
                    sc["placebo_reps"], sc["random_common_cause_reps"], sc["subset_reps"], sc["subset_fraction"],
                    seed=kw["seed"])
        rf.insert(0, "site", site)
        ref.append(rf)
    ref_df = pd.concat(ref, ignore_index=True)
    dw = pd.DataFrame()
    if sc.get("dowhy_refuters"):
        try:
            dw = dowhy_refuters(imputed[0], cfg.treatment, cfg.outcome, adj, kw["seed"], sc["placebo_reps"])
        except Exception as exc:
            dw = pd.DataFrame([dict(refuter="dowhy", error=f"{type(exc).__name__}: {exc}", passed=False)])

    # 4. Alternative adjustment sets (imputed)
    alt_rows = []
    work = CausalDAG.from_json(ctx.dir / STAGES["07"] / "working_dag.json")
    alts = {"expert_dag_set": ident["adjustment_set_expert_dag"],
            "all_pretreatment": sorted(v for v in work.all_pretreatment() if v in imputed[0].columns),
            "unadjusted": []}
    for label, s in alts.items():
        r, pr = _site_estimates(primary, imputed, cfg, s, cfg.site_ids, kw)
        alt_rows += [dict(analysis=label, site=x["site"], adjustment=",".join(s), estimate=x["estimate"],
                          ci_low=x["ci_low"], ci_high=x["ci_high"]) for x in r]
        alt_rows.append(dict(analysis=label, site="pooled", adjustment=",".join(s), estimate=pr["estimate"],
                             ci_low=pr["ci_low"], ci_high=pr["ci_high"]))
    alt_df = pd.DataFrame(alt_rows)

    # 5. Each site alone with only the variables it records (no imputation): why combining is needed
    own_rows, own = [], []
    for site, df in frames.items():
        s = [v for v in adj if v in cfg.available(site)]
        r = estimate(primary, df, cfg.treatment, cfg.outcome, s, **kw)
        own.append((site, r.estimate, r.se))
        own_rows.append(dict(site=site, adjustment=",".join(s), missing=",".join(sorted(set(adj) - set(s))),
                             valid_under_working_dag=work.is_valid_adjustment(s), estimate=r.estimate,
                             ci_low=r.ci_low, ci_high=r.ci_high))
    pr = random_effects([x[1] for x in own], [x[2] for x in own])
    own_rows.append(dict(site="pooled", adjustment="own variables", missing="", valid_under_working_dag=False,
                         estimate=pr["estimate"], ci_low=pr["ci_low"], ci_high=pr["ci_high"]))
    own_df = pd.DataFrame(own_rows)

    # 6. Imputation with site indicators
    ic = cfg["cohort"]["imputation"]
    ivars = _impute_variables(cfg)
    imp_se = impute(frames, ivars, cfg.variables, m=sc["imputations"], iterations=ic["iterations"],
                    seed=cfg["project"]["seed"] + 1, site_effects=not ic["site_effects"])
    r, pr = _site_estimates(primary, imp_se, cfg, adj, cfg.site_ids, kw)
    label = "imputation_with_site_indicators" if not ic["site_effects"] else "imputation_without_site_indicators"
    imp_df = pd.DataFrame([dict(analysis=label, site=x["site"], estimate=x["estimate"], ci_low=x["ci_low"],
                                ci_high=x["ci_high"], fmi=x["fmi"]) for x in r] +
                          [dict(analysis=label, site="pooled", estimate=pr["estimate"], ci_low=pr["ci_low"],
                                ci_high=pr["ci_high"], fmi=np.nan)])

    # 7. Leave-one-site-out
    loso = []
    if sc["leave_one_site_out"] and len(prim) > 2:
        for s in prim["site"]:
            sub = prim[prim["site"] != s]
            r = random_effects(sub["estimate"], sub["se"])
            loso.append(dict(left_out=s, estimate=r["estimate"], ci_low=r["ci_low"], ci_high=r["ci_high"], I2=r["I2"]))
    loso_df = pd.DataFrame(loso)

    ctx.write_csv("09", "e_values.csv", ev_df.round(4))
    ctx.write_csv("09", "negative_controls.csv", nco_df.round(5))
    ctx.write_csv("09", "refuters.csv", ref_df)
    if len(dw):
        ctx.write_csv("09", "dowhy_refuters.csv", dw.round(5))
    ctx.write_csv("09", "alternative_adjustment.csv", alt_df.round(5))
    ctx.write_csv("09", "own_variables_only.csv", own_df.round(5))
    ctx.write_csv("09", "imputation_sensitivity.csv", imp_df.round(5))
    ctx.write_csv("09", "loso.csv", loso_df.round(5))

    failed_ref = ref_df[~ref_df["passed"]]
    failed_nco = nco_df[~nco_df["passed"]]
    failed_dw = dw[~dw["passed"]] if len(dw) else dw
    criteria = [("Placebo / random-cause / subset refuters pass at every site", failed_ref.empty,
                 f"{len(failed_ref)} failures"),
                ("DoWhy refuters pass", failed_dw.empty, f"{len(failed_dw)} failures" if len(dw) else "not run"),
                ("Negative-control outcomes null (CI covers 0)", failed_nco.empty,
                 f"{len(failed_nco)} of {len(nco_df)} non-null" if len(nco_df) else "none configured")]
    results = []
    pooled_ev = ev_df[ev_df["site"] == "pooled"]
    if len(pooled_ev):
        r = pooled_ev.iloc[0]
        results.append(f"Pooled E-value: {r.e_value_point:.2f} (CI bound: {r.e_value_ci:.2f}); RR ≈ {r.rr:.2f}")
    results += [f"{r.analysis} pooled: {r.estimate:+.4f} ({r.ci_low:+.4f} to {r.ci_high:+.4f})"
                for r in alt_df[alt_df.site == "pooled"].itertuples()]
    results += [f"Own variables only, pooled: {pr_own:+.4f}" for pr_own in [own_df.iloc[-1].estimate]]
    results += [f"{label} pooled: {imp_df.iloc[-1].estimate:+.4f}"]
    results += [f"LOSO without {r.left_out}: {r.estimate:+.4f}" for r in loso_df.itertuples()] if len(loso_df) else []
    issues = [f"Refuter failed: {r.site} {r.refuter} (mean {r.mean}, expected {r.expected})" for r in failed_ref.itertuples()]
    issues += [f"DoWhy refuter failed: {r.refuter}" for r in failed_dw.itertuples()] if len(failed_dw) else []
    issues += [f"Negative control {r.outcome} at {r.site}: {r.estimate:+.4f} ({r.ci_low:+.4f} to {r.ci_high:+.4f}) "
               "suggests residual confounding or chance" for r in failed_nco.itertuples()]
    ok = _gate_request(ctx, "09", ["E-values, negative controls, ACER and DoWhy refuters, alternative adjustment "
                                   "sets, each site with its own variables only, imputation with site indicators, "
                                   "leave-one-site-out."],
                       results, criteria, issues, ["Methodologist reviews; every failed check must be discussed in the report."])
    return [ctx.dir / STAGES["08"] / "estimates_by_site.csv"], {"auto_gate_passed": ok}


# ============================================================== stage 10
ROW_LEVEL_FOLDERS = ("harmonised", "cohort", "imputed")


def stage_10(ctx: RunContext):
    from .reporting import build_report
    text = build_report(ctx)
    ctx.write_text("10", "report.md", text)
    import zipfile
    zp = ctx.path("10", "results_package.zip")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        z.write(ctx.cfg.path, "config/" + Path(ctx.cfg.path).name)
        for p in sorted(ctx.dir.rglob("*")):
            if not p.is_file() or p == zp:
                continue
            rel = p.relative_to(ctx.dir)
            # aggregates only: exclude row-level folders
            if rel.parts[1:2] and rel.parts[1] in ROW_LEVEL_FOLDERS:
                continue
            z.write(p, "run/" + str(rel))
    with zipfile.ZipFile(zp) as z:
        leaked = [n for n in z.namelist() if any(f"/{f}/" in n for f in ROW_LEVEL_FOLDERS)]
    criteria = [("Report generated", True, "report.md"),
                ("Results package excludes row-level data", not leaked,
                 f"{', '.join(ROW_LEVEL_FOLDERS)} folders excluded" + (f"; LEAKED: {leaked[:3]}" if leaked else ""))]
    ok = _gate_request(ctx, "10", ["Built report and aggregate-only results package."], [], criteria,
                       ["Demo sign-offs present: report carries a DEMO banner."] if ctx.is_demo() else [],
                       ["PI approves release; site output checkers clear disclosure."])
    return [], {"auto_gate_passed": ok}


STAGE_FUNCS = {"01": stage_01, "02": stage_02, "03": stage_03, "04": stage_04, "05": stage_05,
               "06": stage_06, "07": stage_07, "08": stage_08, "09": stage_09, "10": stage_10}


def run_stage(ctx: RunContext, stage: str, force: bool = False) -> dict:
    stage = f"{int(stage):02d}"
    if not force:
        ctx.require_previous(stage)
    started = _now()
    inputs, extra = STAGE_FUNCS[stage](ctx)
    m = ctx.write_manifest(stage, inputs, started, extra)
    passed = extra.get("criteria_passed", extra.get("auto_gate_passed"))
    status = "criteria passed" if passed else "criteria not all passed"
    if extra.get("pending"):
        status += f"; {extra['pending']}"
    ctx.log_decision(stage, f"Stage {stage} run", f"gate type {ctx.cfg.gate_type(stage)}; {status}")
    return m


def run_all(ctx: RunContext, auto_approve_demo: bool = False, start: str = "01", stop: str = "10") -> None:
    for s in [k for k in STAGES if start <= k <= stop]:
        if ctx.is_approved(s):
            continue
        run_stage(ctx, s)
        if ctx.cfg.gate_type(s) == "auto":
            if not ctx.is_approved(s):
                raise GateError(f"Auto gate {s} failed; see {ctx.stage_dir(s)}/gate_request.md")
            continue
        if auto_approve_demo:
            if s == "06":
                demo_decide_edits(ctx)
            ctx.signoff(s, DEMO_SIGNER, "approve", "auto-approved in demo mode (synthetic data only)", "demo")
        else:
            print(f"Stage {s} finished. Waiting for human sign-off: {ctx.stage_dir(s)}/gate_request.md")
            return
