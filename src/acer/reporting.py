"""Assemble the final markdown report from stage artefacts."""

from __future__ import annotations

import json

import pandas as pd

from .run import STAGES, RunContext


def _md(df: pd.DataFrame) -> str:
    if df is None or df.empty:
        return "_none_"
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |", "|" + "---|" * len(cols)]
    for _, r in df.iterrows():
        cells = []
        for c in cols:
            v = r[c]
            if isinstance(v, float) and v != v:
                cells.append("")
            else:
                cells.append(f"{v:.4f}" if isinstance(v, float) else str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def build_report(ctx: RunContext) -> str:
    d = ctx.dir
    cfg = ctx.cfg
    rd = lambda s, n: pd.read_csv(d / STAGES[s] / n) if (d / STAGES[s] / n).exists() else pd.DataFrame()
    est = rd("08", "estimates_by_site.csv")
    pooled = json.loads((d / STAGES["08"] / "pooled.json").read_text())
    ident = json.loads((d / STAGES["07"] / "identification.json").read_text())
    prim = cfg["estimation"]["primary"]
    p = pooled[prim]
    ev = rd("09", "e_values.csv")
    pev = ev[ev["site"] == "pooled"] if not ev.empty else ev
    L = []
    if ctx.is_demo():
        L += ["> **DEMO RUN.** Gates were auto-approved (`AUTO-DEMO`). Synthetic data only. "
              "Not valid for any real-world conclusion.", ""]
    L += [f"# {cfg['project'].get('name', 'ACER study')}", "",
          f"Run `{cfg.run_id}` · config hash `{cfg.hash()}`", "",
          "## 1. Main result", "",
          f"Estimand: **{cfg['question']['estimand']}** of `{cfg.treatment}` on `{cfg.outcome}`, "
          f"{est['scale'].iloc[0].replace('_', ' ')} scale.", "",
          f"Pooled {prim.upper()} estimate (random effects, {p['k']} sites): **{p['estimate']:+.4f}** "
          f"(95% CI {p['ci_low']:+.4f} to {p['ci_high']:+.4f}; HKSJ {p.get('hksj_ci_low', float('nan')):+.4f} "
          f"to {p.get('hksj_ci_high', float('nan')):+.4f}). Heterogeneity I² = {p['I2']:.0%}, "
          f"τ² = {p['tau2']:.2e}" + (f"; 95% prediction interval {p['prediction_low']:+.4f} to {p['prediction_high']:+.4f}."
                                     if "prediction_low" in p else "."), ""]
    if len(pev):
        r = pev.iloc[0]
        L += [f"E-value: {r.e_value_point:.2f} for the point estimate, {r.e_value_ci:.2f} for the CI bound "
              "(strength of association, on the risk-ratio scale, that an unmeasured confounder would need with "
              "both treatment and outcome to explain the result away).", ""]
    L += ["## 2. Question and data", "",
          _md(rd("02", "site_inventory.csv").drop(columns=["columns"], errors="ignore")), "",
          "### Fields recorded at each site", "", _md(rd("03", "availability.csv")), "",
          "### Cohort flow", "", _md(rd("04", "flow.csv")), "",
          "### Baseline characteristics", "", _md(rd("04", "table1.csv")), "",
          "## 3. Causal model", "",
          "Expert DAG (stage 05) in dagitty syntax:", "", "```",
          (d / STAGES["05"] / "expert_dag.dagitty").read_text().strip(), "```", "",
          (d / STAGES["06"] / "dag_comparison.md").read_text().replace("# Discovery vs expert DAG", "### Discovery vs expert DAG"),
          "### Proposed edits and decisions", "", _md(rd("06", "proposed_edits.csv")), "",
          "## 4. Identification", "",
          f"Adjustment set ({ident['how_chosen']}): `{', '.join(ident['adjustment_set'])}`; "
          f"valid under working DAG: {ident['valid_under_working_dag']}. DoWhy back-door set (cross-check): "
          f"`{ident.get('dowhy_backdoor_set')}`. Sites recording the whole set: "
          f"{', '.join(ident.get('sites_recording_full_set', [])) or 'none'}.", "",
          _md(rd("07", "positivity.csv")), "",
          "## 5. Estimates", "",
          _md(est[[c for c in ["site", "estimator", "estimate", "se", "ci_low", "ci_high", "fmi", "n", "n_treated"]
                   if c in est.columns]]), "",
          "FMI: fraction of missing information, the share of each estimate's variance due to imputed values.", "",
          "Balance after weighting (max |SMD| per site): " +
          ", ".join(f"{s}: {g['smd_weighted'].abs().max():.3f}" for s, g in rd("08", "balance.csv").groupby("site")), "",
          "## 6. Sensitivity analyses", "",
          "### E-values", "", _md(ev), "",
          "### Negative-control outcomes", "", _md(rd("09", "negative_controls.csv")), "",
          "### Refuters", "", _md(rd("09", "refuters.csv")), "",
          "### DoWhy refuters (one imputed dataset)", "", _md(rd("09", "dowhy_refuters.csv")), "",
          "### Each site alone, with only the variables it records", "", _md(rd("09", "own_variables_only.csv")), "",
          "### Imputation model", "", _md(rd("09", "imputation_sensitivity.csv")), "",
          "### Alternative adjustment sets", "", _md(rd("09", "alternative_adjustment.csv")), "",
          "### Leave one site out", "", _md(rd("09", "loso.csv")), "",
          "## 7. Limitations (fill in)", "",
          "- Untestable assumptions: no unmeasured confounding beyond the DAG, correct DAG, positivity, consistency, no interference.",
          "- Discovery and estimation used the same data; discovered edits should be treated as exploratory.",
          "- Fields not recorded at a site were multiply imputed from other sites, assuming relationships transport "
          "across sites; variable pairs recorded together at no site could not be tested.",
          "- Measurement and coding differences between sites.", "",
          "## 8. Sign-offs", "", "| Stage | Status |", "|---|---|",
          *[f"| {v} | {ctx.gate_status(k)} |" for k, v in STAGES.items() if k != "10"], "",
          "## 9. Decision log", "", (d / "decision_log.md").read_text().replace("# Decision log", "").strip(), "",
          "## Appendix: reporting checklist", "",
          "Complete STROBE + RECORD (+ RECORD-PE for drug studies) and TARGET (target trial emulation) items "
          "and attach.", ""]
    return "\n".join(L)
