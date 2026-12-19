"""Sensitivity analyses and refutation tests."""

from __future__ import annotations

import numpy as np
import pandas as pd

from .estimation.estimators import estimate


def e_value_rr(rr: float) -> float:
    """E-value for a risk ratio (VanderWeele & Ding 2017)."""
    if np.isnan(rr):
        return float("nan")
    rr = 1 / rr if rr < 1 else rr
    return float(rr + np.sqrt(rr * (rr - 1)))


def e_values_from_rd(rd: float, ci_low: float, ci_high: float, p0: float) -> dict:
    """Convert a risk difference to a risk ratio with control risk p0, then E-values.

    The CI bound closest to the null is used for the CI E-value; if the CI
    crosses the null, its E-value is 1."""
    if p0 <= 0:
        return {"rr": float("nan"), "e_value_point": float("nan"), "e_value_ci": float("nan")}
    rr = (p0 + rd) / p0
    lo, hi = (p0 + ci_low) / p0, (p0 + ci_high) / p0
    if lo <= 1 <= hi:
        e_ci = 1.0
    else:
        e_ci = e_value_rr(hi if rr < 1 else lo)
    return {"rr": float(rr), "rr_ci_low": float(lo), "rr_ci_high": float(hi),
            "e_value_point": e_value_rr(rr), "e_value_ci": float(e_ci),
            "note": "RD converted to RR using estimated control risk"}


def e_values_from_md(md: float, ci_low: float, ci_high: float, sd_y: float) -> dict:
    """Continuous outcome: standardise (d = md / sd), RR ~ exp(0.91 d) (VanderWeele 2017)."""
    conv = lambda x: float(np.exp(0.91 * x / sd_y))
    rr, lo, hi = conv(md), conv(ci_low), conv(ci_high)
    e_ci = 1.0 if lo <= 1 <= hi else e_value_rr(hi if rr < 1 else lo)
    return {"rr": rr, "e_value_point": e_value_rr(rr), "e_value_ci": e_ci,
            "note": "standardised mean difference approximation"}


def refute(df: pd.DataFrame, treatment: str, outcome: str, covariates: list[str], est_kwargs: dict,
           original: float, placebo_reps=10, rcc_reps=5, subset_reps=10, subset_fraction=0.8,
           seed=0) -> pd.DataFrame:
    """DoWhy-style refuters implemented directly:

    * placebo_treatment: permute treatment -> expect ~0
    * random_common_cause: add N(0,1) covariate -> expect ~original
    * data_subset: random subsets -> expect ~original
    """
    rng = np.random.default_rng(seed)
    rows = []

    def run(d, cov):
        return estimate(df=d, treatment=treatment, outcome=outcome, covariates=cov, **est_kwargs).estimate

    vals = []
    for _ in range(placebo_reps):
        d = df.copy()
        d[treatment] = rng.permutation(d[treatment].to_numpy())
        vals.append(run(d, covariates))
    rows.append(_summ("placebo_treatment", vals, expected=0.0, original=original))

    vals = []
    for _ in range(rcc_reps):
        d = df.copy()
        d["_random_cc"] = rng.normal(size=len(d))
        vals.append(run(d, covariates + ["_random_cc"]))
    rows.append(_summ("random_common_cause", vals, expected=original, original=original))

    vals = []
    for _ in range(subset_reps):
        d = df.sample(frac=subset_fraction, random_state=int(rng.integers(1 << 31)))
        vals.append(run(d, covariates))
    rows.append(_summ("data_subset", vals, expected=original, original=original))
    return pd.DataFrame(rows)


def _summ(name, vals, expected, original):
    vals = np.asarray(vals)
    mean, sd = float(vals.mean()), float(vals.std(ddof=1)) if len(vals) > 1 else 0.0
    # pass if expected value lies within mean +/- 2 SD of refuter distribution (or close in abs terms)
    tol = max(2 * sd, 0.1 * abs(original), 1e-3)
    return dict(refuter=name, expected=round(expected, 5), mean=round(mean, 5), sd=round(sd, 5),
                reps=len(vals), passed=bool(abs(mean - expected) <= tol))
