"""Cohort construction: eligibility, complete-case handling, flow and Table 1."""

from __future__ import annotations

import re

import pandas as pd

from .quality import smd


def build_cohort(df: pd.DataFrame, inclusion: list[str], needed: list[str],
                 missing: str = "complete_case", unavailable=()) -> tuple[pd.DataFrame, list[dict]]:
    """Apply inclusion rules in order, then the missing-data rule on ``needed``.

    A rule that refers to a field the site does not record (``unavailable``) cannot be
    applied there; it is skipped and the flow says so, because eligibility then differs
    between sites."""
    flow = [{"step": "harmonised records", "n": len(df)}]
    out = df
    for q in inclusion:
        missing_fields = [v for v in unavailable if re.search(rf"\b{re.escape(v)}\b", q)]
        if missing_fields:
            flow.append({"step": f"not applied (field not recorded): {q}", "n": len(out)})
            continue
        out = out.query(q)
        flow.append({"step": f"inclusion: {q}", "n": len(out)})
    if missing == "complete_case":
        cols = [c for c in needed if c in out]
        out = out.dropna(subset=cols)
        flow.append({"step": f"complete cases on {len(cols)} analysis variables", "n": len(out)})
    elif missing != "none":
        raise ValueError(f"Unsupported missing-data option '{missing}' (use complete_case, "
                         "or impute upstream, e.g. with multiple imputation, and set 'none')")
    return out.reset_index(drop=True), flow


def suppress(n: int, min_cell: int):
    return n if n >= min_cell or n == 0 else f"<{min_cell}"


def table1(df: pd.DataFrame, treatment: str, variables: list[str], dictionary: dict,
           site: str, min_cell: int) -> pd.DataFrame:
    t1, t0 = df[df[treatment] == 1], df[df[treatment] == 0]
    rows = [dict(site=site, variable="N", treated=suppress(len(t1), min_cell),
                 control=suppress(len(t0), min_cell), smd="")]
    for v in variables:
        spec = dictionary.get(v, {})
        if spec.get("type") == "binary":
            a, b = int(t1[v].sum()), int(t0[v].sum())
            fmt = lambda k, n: f"{suppress(k, min_cell)} ({100 * k / max(n, 1):.1f}%)" if k >= min_cell else f"{suppress(k, min_cell)}"
            rows.append(dict(site=site, variable=v, treated=fmt(a, len(t1)), control=fmt(b, len(t0)),
                             smd=round(smd(t1[v], t0[v]), 3)))
        else:
            rows.append(dict(site=site, variable=v,
                             treated=f"{t1[v].mean():.2f} ({t1[v].std():.2f})",
                             control=f"{t0[v].mean():.2f} ({t0[v].std():.2f})",
                             smd=round(smd(t1[v], t0[v]), 3)))
    return pd.DataFrame(rows)
