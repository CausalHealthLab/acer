"""Estimation across multiply imputed datasets, combined by Rubin's rules."""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats

from .estimators import estimate


def rubin(estimates, ses) -> dict:
    """Rubin's rules: pooled estimate, total SE, Barnard-Rubin-style df (large-sample form),
    95% CI and the fraction of missing information (FMI)."""
    q = np.asarray(estimates, float)
    u = np.asarray(ses, float) ** 2
    m = len(q)
    qbar, ubar = float(q.mean()), float(u.mean())
    b = float(q.var(ddof=1)) if m > 1 else 0.0
    t = ubar + (1 + 1 / m) * b
    if b > 0:
        r = (1 + 1 / m) * b / ubar
        df = (m - 1) * (1 + 1 / r) ** 2
        tcrit = float(stats.t.ppf(0.975, df))
    else:
        df, tcrit = float("inf"), float(stats.norm.ppf(0.975))
    se = float(np.sqrt(t))
    return {"estimate": qbar, "se": se, "ci_low": qbar - tcrit * se, "ci_high": qbar + tcrit * se,
            "df": df, "fmi": float((1 + 1 / m) * b / t) if t > 0 else 0.0, "within_var": ubar,
            "between_var": b, "m": m}


def estimate_mi(name: str, imputed: list[pd.DataFrame], treatment: str, outcome: str, covariates: list[str],
                **kw) -> dict:
    """Run one estimator on every imputed dataset and combine. Returns a flat dict like
    ``Estimate.as_dict()`` plus ``fmi`` and ``m``."""
    fits = [estimate(name, d, treatment, outcome, covariates, **kw) for d in imputed]
    r = rubin([f.estimate for f in fits], [f.se for f in fits])
    f0 = fits[0]
    mean = lambda attr: (float(np.mean([getattr(f, attr) for f in fits]))
                         if getattr(f0, attr) is not None else None)
    return {"estimator": name, "estimand": f0.estimand, "scale": f0.scale, "estimate": r["estimate"],
            "se": r["se"], "ci_low": r["ci_low"], "ci_high": r["ci_high"], "n": f0.n,
            "n_treated": f0.n_treated, "mean_y1": mean("mean_y1"), "mean_y0": mean("mean_y0"),
            "note": f"{f0.note}; Rubin's rules over {r['m']} imputations", "fmi": r["fmi"], "m": r["m"]}
