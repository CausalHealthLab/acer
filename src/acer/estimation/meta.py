"""Random-effects meta-analysis of per-site estimates (DerSimonian-Laird).

Only aggregates (estimate, SE) are needed, so this works for federated studies.
For few sites (< 5), prefer REML with the Hartung-Knapp-Sidik-Jonkman
adjustment; ACER reports HKSJ intervals as well.
"""

from __future__ import annotations

import numpy as np
from scipy import stats


def random_effects(est, se, labels=None) -> dict:
    y = np.asarray(est, float)
    v = np.asarray(se, float) ** 2
    k = len(y)
    w = 1 / v
    fe = np.sum(w * y) / np.sum(w)
    q = float(np.sum(w * (y - fe) ** 2))
    c = np.sum(w) - np.sum(w ** 2) / np.sum(w)
    tau2 = max(0.0, (q - (k - 1)) / c) if k > 1 else 0.0
    wr = 1 / (v + tau2)
    mu = float(np.sum(wr * y) / np.sum(wr))
    se_mu = float(np.sqrt(1 / np.sum(wr)))
    i2 = max(0.0, (q - (k - 1)) / q) if q > 0 and k > 1 else 0.0
    out = {
        "method": "DerSimonian-Laird random effects",
        "k": k,
        "estimate": mu,
        "se": se_mu,
        "ci_low": mu - 1.959964 * se_mu,
        "ci_high": mu + 1.959964 * se_mu,
        "fixed_effect": float(fe),
        "Q": q,
        "Q_p": float(1 - stats.chi2.cdf(q, k - 1)) if k > 1 else None,
        "tau2": float(tau2),
        "I2": float(i2),
    }
    if k > 2:
        tcrit = stats.t.ppf(0.975, k - 2)
        half = tcrit * np.sqrt(tau2 + se_mu ** 2)
        out["prediction_low"], out["prediction_high"] = mu - half, mu + half
    if k > 1:
        # HKSJ adjustment
        q_hk = np.sum(wr * (y - mu) ** 2) / (k - 1)
        se_hk = float(np.sqrt(q_hk / np.sum(wr)))
        tcrit = stats.t.ppf(0.975, k - 1)
        out["hksj_ci_low"], out["hksj_ci_high"] = mu - tcrit * se_hk, mu + tcrit * se_hk
    if labels is not None:
        out["weights"] = {str(l): float(wi / np.sum(wr)) for l, wi in zip(labels, wr)}
    return out
