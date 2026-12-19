"""Multiple imputation of fields that some sites do not record (systematically missing variables).

The harmonised cohorts are stacked and every missing value, whether a site does not
record the field at all or a patient's value is missing, is filled by chained equations
(MICE). Each variable is modelled from all the others with a linear or logistic model
fitted on the sites that record it. Parameter uncertainty is propagated by refitting on
a bootstrap resample at every step (approximate Bayesian bootstrap), and values are drawn
from the predictive distribution rather than set to the prediction.

Key assumption (transportability): the relationship between a variable and the
others is the same at sites that record it and sites that do not. Treatment and
outcome are always predictors, so the imputation model is compatible with the
analysis model. ``site_effects=True`` adds site indicators as predictors; an
indicator for a site that never records the variable cannot be estimated and is
shrunk to zero by the penalised fit. That makes it a sensitivity analysis, not a
fix for violated transportability.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression

SITE_COL = "site"
IMP_COL = "imp"


def stack(frames: dict[str, pd.DataFrame], variables: list[str]) -> pd.DataFrame:
    """Stack site cohorts on the given variables, adding a ``site`` column."""
    parts = []
    for site, df in frames.items():
        d = pd.DataFrame({v: df[v] if v in df.columns else np.nan for v in variables})
        parts.append(d.assign(**{SITE_COL: site}))
    return pd.concat(parts, ignore_index=True)


def missingness(frames: dict[str, pd.DataFrame], variables: list[str]) -> pd.DataFrame:
    """Share of missing values per variable and site (1.0 = the site does not record it)."""
    return pd.DataFrame({s: {v: float(df[v].isna().mean()) if v in df else 1.0 for v in variables}
                         for s, df in frames.items()})


def _is_binary(x: pd.Series) -> bool:
    u = set(pd.unique(x.dropna()))
    return len(u) <= 2 and u <= {0, 1, 0.0, 1.0}


def impute(frames: dict[str, pd.DataFrame], variables: list[str], dictionary: dict | None = None,
           m: int = 20, iterations: int = 10, seed: int = 0, site_effects: bool = False) -> list[pd.DataFrame]:
    """Return ``m`` completed stacked datasets (columns: variables + ``site`` + ``imp``)."""
    dictionary = dictionary or {}
    data = stack(frames, variables)
    miss = data[variables].isna()
    targets = [v for v in sorted(variables, key=lambda v: miss[v].mean()) if miss[v].any()]
    for v in targets:
        if miss[v].all():
            raise ValueError(f"'{v}' is recorded at no site; it cannot be imputed")
    binary = {v: _is_binary(data[v]) for v in variables}
    sites = pd.get_dummies(data[SITE_COL], prefix="site", drop_first=True, dtype=float) if site_effects else None
    rng = np.random.default_rng(seed)
    out = []
    for k in range(m):
        d = data[variables].copy()
        for v in targets:  # start from random draws of observed values
            obs = d.loc[~miss[v], v].to_numpy()
            d.loc[miss[v], v] = rng.choice(obs, size=int(miss[v].sum()))
        for _ in range(iterations):
            for v in targets:
                preds = [c for c in variables if c != v]
                X = d[preds].to_numpy(float)
                if sites is not None:
                    X = np.column_stack([X, sites.to_numpy()])
                mu, sd = X.mean(0), X.std(0)
                sd[sd == 0] = 1.0
                X = (X - mu) / sd
                o = np.flatnonzero(~miss[v].to_numpy())
                bs = rng.choice(o, size=len(o), replace=True)   # approximate Bayesian bootstrap
                tgt = np.flatnonzero(miss[v].to_numpy())
                y = d[v].to_numpy(float)
                if binary[v]:
                    model = LogisticRegression(max_iter=1000).fit(X[bs], y[bs])
                    p = model.predict_proba(X[tgt])[:, 1]
                    d.iloc[tgt, d.columns.get_loc(v)] = rng.binomial(1, p).astype(float)
                else:
                    model = LinearRegression().fit(X[bs], y[bs])
                    resid_sd = float(np.std(y[bs] - model.predict(X[bs]), ddof=X.shape[1] + 1))
                    draw = model.predict(X[tgt]) + rng.normal(0, resid_sd, len(tgt))
                    lo, hi = dictionary.get(v, {}).get("range", (-np.inf, np.inf))
                    d.iloc[tgt, d.columns.get_loc(v)] = np.clip(draw, lo, hi)
        out.append(d.assign(**{SITE_COL: data[SITE_COL].to_numpy(), IMP_COL: k}))
    return out
