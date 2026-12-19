"""Data-quality checks on harmonised site data."""

from __future__ import annotations

import numpy as np
import pandas as pd


def smd(a: pd.Series, b: pd.Series, wa=None, wb=None) -> float:
    """Standardised mean difference (pooled SD), optionally weighted."""
    a, b = pd.to_numeric(a, errors="coerce"), pd.to_numeric(b, errors="coerce")
    ma, mb = a.notna(), b.notna()
    wa = np.ones(len(a)) if wa is None else np.asarray(wa)
    wb = np.ones(len(b)) if wb is None else np.asarray(wb)
    a, wa = a[ma].to_numpy(), wa[ma.to_numpy()]
    b, wb = b[mb].to_numpy(), wb[mb.to_numpy()]
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    mua, mub = np.average(a, weights=wa), np.average(b, weights=wb)
    va = np.average((a - mua) ** 2, weights=wa)
    vb = np.average((b - mub) ** 2, weights=wb)
    sd = np.sqrt((va + vb) / 2)
    return float((mua - mub) / sd) if sd > 0 else 0.0


def quality_report(df: pd.DataFrame, dictionary: dict, site: str) -> pd.DataFrame:
    rows = []
    n = len(df)
    for v in df.columns:
        spec = dictionary.get(v, {})
        if spec.get("type") == "id":
            rows.append(dict(site=site, variable=v, n=n, missing_frac=float(df[v].isna().mean()),
                             duplicates=int(df[v].duplicated().sum())))
            continue
        x = df[v]
        r = dict(site=site, variable=v, n=n, missing_frac=round(float(x.isna().mean()), 4))
        if spec.get("type") in ("continuous", "count"):
            r.update(mean=round(float(x.mean()), 3), sd=round(float(x.std()), 3),
                     p01=round(float(x.quantile(0.01)), 3), p99=round(float(x.quantile(0.99)), 3))
            if "range" in spec:
                lo, hi = spec["range"]
                r["out_of_range"] = int(((x < lo) | (x > hi)).sum())
        elif spec.get("type") == "binary":
            r["mean"] = round(float(x.mean()), 4)
            bad = x.notna() & ~x.isin([0, 1])
            r["out_of_range"] = int(bad.sum())
        rows.append(r)
    return pd.DataFrame(rows)


def between_site_smd(frames: dict[str, pd.DataFrame], dictionary: dict) -> pd.DataFrame:
    """SMD of each variable at each site vs. all other sites pooled."""
    rows = []
    names = list(frames)
    for v, spec in dictionary.items():
        if spec.get("type") not in ("continuous", "binary", "count"):
            continue
        for s in names:
            others = pd.concat([frames[o][v] for o in names if o != s]) if len(names) > 1 else frames[s][v]
            rows.append(dict(variable=v, site=s, smd_vs_rest=round(smd(frames[s][v], others), 3)))
    return pd.DataFrame(rows)
