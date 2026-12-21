"""Average treatment effect estimators: g-computation, IPW, cross-fitted AIPW.

All estimators return an ``Estimate`` with point estimate, standard error and
95% CI. Binary outcomes give a risk difference; continuous outcomes a mean
difference. ATE and ATT are supported.

Standard errors:
  * AIPW: influence-function based (valid with cross-fitting).
  * IPW (Hajek): influence-function based, treating the propensity as known
    (conservative for ATE); bootstrap via ``bootstrap_se`` if needed.
  * g-computation: nonparametric bootstrap.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier, HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.model_selection import KFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

Z95 = 1.959963984540054


@dataclass
class Estimate:
    estimator: str
    estimand: str
    scale: str
    estimate: float
    se: float
    ci_low: float
    ci_high: float
    n: int
    n_treated: int
    mean_y1: float | None = None
    mean_y0: float | None = None
    note: str = ""

    def as_dict(self):
        return asdict(self)


def is_binary(y) -> bool:
    u = np.unique(y[~np.isnan(y)])
    return len(u) <= 2 and set(u.tolist()) <= {0.0, 1.0}


def _weak_l2_logistic():
    # near-unpenalised logistic regression; scikit-learn >= 1.10 renamed C to alpha (= 1/C)
    import inspect
    if "alpha" in inspect.signature(LogisticRegression).parameters:
        return LogisticRegression(max_iter=2000, alpha=1e-4)
    return LogisticRegression(max_iter=2000, C=1e4)


def make_learner(kind: str, binary: bool, seed: int = 0):
    if kind == "logistic":
        if binary:
            return make_pipeline(StandardScaler(), _weak_l2_logistic())
        return make_pipeline(StandardScaler(), LinearRegression())
    if kind == "gbm":
        if binary:
            return HistGradientBoostingClassifier(max_iter=200, learning_rate=0.05,
                                                  max_leaf_nodes=15, random_state=seed)
        return HistGradientBoostingRegressor(max_iter=200, learning_rate=0.05,
                                             max_leaf_nodes=15, random_state=seed)
    raise ValueError(f"Unknown learner '{kind}' (use logistic or gbm)")


def _predict(model, X, binary):
    return model.predict_proba(X)[:, 1] if binary else model.predict(X)


def _arrays(df, treatment, outcome, covariates):
    X = df[covariates].to_numpy(dtype=float) if covariates else np.zeros((len(df), 1))
    a = df[treatment].to_numpy(dtype=float)
    y = df[outcome].to_numpy(dtype=float)
    return X, a, y


def _finish(name, estimand, scale, est, se, n, n1, m1=None, m0=None, note=""):
    return Estimate(name, estimand, scale, float(est), float(se), float(est - Z95 * se),
                    float(est + Z95 * se), int(n), int(n1),
                    None if m1 is None else float(m1), None if m0 is None else float(m0), note)


def propensity(df, treatment, covariates, learner="logistic", seed=0, trim=0.0):
    X, a, _ = _arrays(df, treatment, treatment, covariates)
    m = make_learner(learner, True, seed).fit(X, a)
    e = m.predict_proba(X)[:, 1]
    return np.clip(e, trim, 1 - trim) if trim else e


def gcomp(df, treatment, outcome, covariates, learner="logistic", estimand="ATE",
          seed=0, n_boot=100) -> Estimate:
    X, a, y = _arrays(df, treatment, outcome, covariates)
    binary = is_binary(y)

    def point(X, a, y):
        XA = np.column_stack([X, a])
        m = make_learner(learner, binary, seed).fit(XA, y)
        mu1 = _predict(m, np.column_stack([X, np.ones_like(a)]), binary)
        mu0 = _predict(m, np.column_stack([X, np.zeros_like(a)]), binary)
        w = a if estimand == "ATT" else np.ones_like(a)
        return np.average(mu1, weights=w), np.average(mu0, weights=w)

    m1, m0 = point(X, a, y)
    rng = np.random.default_rng(seed)
    boots = []
    for _ in range(n_boot):
        i = rng.integers(0, len(y), len(y))
        b1, b0 = point(X[i], a[i], y[i])
        boots.append(b1 - b0)
    scale = "risk_difference" if binary else "mean_difference"
    return _finish("gcomp", estimand, scale, m1 - m0, np.std(boots, ddof=1), len(y), a.sum(), m1, m0,
                   f"bootstrap SE ({n_boot} reps)")


def ipw(df, treatment, outcome, covariates, learner="logistic", estimand="ATE",
        seed=0, trim=0.01) -> Estimate:
    X, a, y = _arrays(df, treatment, outcome, covariates)
    e = propensity(df, treatment, covariates, learner, seed, trim)
    if estimand == "ATT":
        w1, w0 = a, (1 - a) * e / (1 - e)
    else:
        w1, w0 = a / e, (1 - a) / (1 - e)
    m1 = np.sum(w1 * y) / np.sum(w1)
    m0 = np.sum(w0 * y) / np.sum(w0)
    n = len(y)
    # Hajek influence function (propensity treated as fixed)
    if1 = w1 * (y - m1) / np.mean(w1)
    if0 = w0 * (y - m0) / np.mean(w0)
    se = np.std(if1 - if0, ddof=1) / np.sqrt(n)
    scale = "risk_difference" if is_binary(y) else "mean_difference"
    return _finish("ipw", estimand, scale, m1 - m0, se, n, a.sum(), m1, m0,
                   f"Hajek weights, trimmed at {trim}")


def aipw(df, treatment, outcome, covariates, learner="logistic", estimand="ATE",
         folds=5, seed=0, trim=0.01) -> Estimate:
    X, a, y = _arrays(df, treatment, outcome, covariates)
    binary = is_binary(y)
    n = len(y)
    e = np.zeros(n)
    mu1 = np.zeros(n)
    mu0 = np.zeros(n)
    kf = KFold(n_splits=folds, shuffle=True, random_state=seed)
    for tr, te in kf.split(X):
        pm = make_learner(learner, True, seed).fit(X[tr], a[tr])
        e[te] = pm.predict_proba(X[te])[:, 1]
        for arm, store in ((1, mu1), (0, mu0)):
            idx = tr[a[tr] == arm]
            om = make_learner(learner, binary, seed).fit(X[idx], y[idx])
            store[te] = _predict(om, X[te], binary)
    e = np.clip(e, trim, 1 - trim)
    if estimand == "ATT":
        p = a.mean()
        psi = (a * (y - mu0) - (1 - a) * e / (1 - e) * (y - mu0)) / p
        est = psi.mean()
        if_ = psi - a * est / p
        m1 = np.mean(y[a == 1])
        m0 = m1 - est
    else:
        phi1 = mu1 + a / e * (y - mu1)
        phi0 = mu0 + (1 - a) / (1 - e) * (y - mu0)
        m1, m0 = phi1.mean(), phi0.mean()
        est = m1 - m0
        if_ = phi1 - phi0 - est
    se = np.std(if_, ddof=1) / np.sqrt(n)
    scale = "risk_difference" if binary else "mean_difference"
    return _finish("aipw", estimand, scale, est, se, n, a.sum(), m1, m0,
                   f"{folds}-fold cross-fitting, {learner} nuisances, IF-based SE")


def doubleml_irm(df, treatment, outcome, covariates, learner="logistic", estimand="ATE",
                 folds=5, seed=0, trim=0.01) -> Estimate:
    """Independent cross-check: DoubleML's interactive regression model (IRM), cross-fitted."""
    try:
        import doubleml as dml
    except ImportError as exc:
        raise ImportError(
            "The 'doubleml' estimator needs DoubleML. Install it with "
            "`pip install --upgrade acer-learn` (DoubleML is a standard dependency), or remove 'doubleml' from the "
            "configured estimators (and record that in the decision log)."
        ) from exc

    X, a, y = _arrays(df, treatment, outcome, covariates)
    binary = is_binary(y)
    cols = [f"x{i}" for i in range(X.shape[1])]
    frame = pd.DataFrame(X, columns=cols).assign(_a=a, _y=y)
    data = dml.DoubleMLData(frame, y_col="_y", d_cols="_a", x_cols=cols)
    np.random.seed(seed)
    obj = dml.DoubleMLIRM(data, make_learner(learner, binary, seed), make_learner(learner, True, seed),
                          n_folds=folds, score="ATTE" if estimand == "ATT" else "ATE",
                          trimming_threshold=trim)
    obj.fit()
    est, se = float(obj.coef[0]), float(obj.se[0])
    scale = "risk_difference" if binary else "mean_difference"
    return _finish("doubleml", estimand, scale, est, se, len(y), a.sum(), note=f"DoubleML IRM, {folds} folds")


ESTIMATORS = {"gcomp": gcomp, "ipw": ipw, "aipw": aipw, "doubleml": doubleml_irm}


def estimate(name: str, df: pd.DataFrame, treatment: str, outcome: str, covariates: list[str],
             learner: str, estimand: str, folds: int, seed: int, trim: float, n_boot: int = 100) -> Estimate:
    if name == "aipw":
        return aipw(df, treatment, outcome, covariates, learner, estimand, folds, seed, trim)
    if name == "ipw":
        return ipw(df, treatment, outcome, covariates, learner, estimand, seed, trim)
    if name == "gcomp":
        return gcomp(df, treatment, outcome, covariates, learner, estimand, seed, n_boot=n_boot)
    if name == "doubleml":
        return doubleml_irm(df, treatment, outcome, covariates, learner, estimand, folds, seed, trim)
    raise ValueError(f"Unknown estimator '{name}'")


def weights(df, treatment, covariates, learner="logistic", estimand="ATE", seed=0, trim=0.01):
    a = df[treatment].to_numpy(dtype=float)
    e = propensity(df, treatment, covariates, learner, seed, trim)
    if estimand == "ATT":
        return np.where(a == 1, 1.0, e / (1 - e))
    return np.where(a == 1, 1 / e, 1 / (1 - e))
