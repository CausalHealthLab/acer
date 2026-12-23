"""Small shared functions for estimating a treatment effect.

Kept in one place because notebooks 4 to 7 use them. Everything else is written
out in the notebooks themselves.
"""

import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.model_selection import StratifiedKFold


def model_inputs(cohort, variables):
    """Return the chosen variables as numbers, ready for a model.

    Ethnicity becomes two yes/no columns (asian, black; White is the reference).
    Year becomes one yes/no column, year_2020, because the causal diagram says
    2020 was the year that differed.
    """
    columns = {}
    for v in variables:
        if v == "ethnicity":
            columns["asian"] = (cohort.ethnicity == "asian").astype(int)
            columns["black"] = (cohort.ethnicity == "black").astype(int)
        elif v == "year":
            columns["year_2020"] = (cohort.year == 2020).astype(int)
        else:
            columns[v] = cohort[v]
    return pd.DataFrame(columns, index=cohort.index)


def nuisance_model(seed):
    """A small, cautious XGBoost model for predicting a yes/no result."""
    return xgb.XGBClassifier(n_estimators=150, max_depth=3, learning_rate=0.05,
                             subsample=0.8, random_state=seed, n_jobs=4)


def aipw_att(X, treated, outcome, folds=5, seed=42):
    """Average effect in the treated, by augmented inverse probability weighting.

    Combines two models: each patient's chance of treatment, and each patient's
    expected outcome without treatment. The answer is right if either model is
    right ("doubly robust"). Each patient is predicted by models that never saw
    them ("cross-fitting").

    Returns a dict with the estimate, standard error, 95% confidence interval,
    and each patient's predicted chance of treatment.
    """
    t = np.asarray(treated)
    y = np.asarray(outcome, dtype=float)
    p_treated = np.empty(len(t))
    y_if_untreated = np.empty(len(t))
    binary = set(np.unique(y)) <= {0, 1}

    splitter = StratifiedKFold(folds, shuffle=True, random_state=seed)
    for train, test in splitter.split(X, t):
        p_treated[test] = nuisance_model(seed).fit(X.iloc[train], t[train]).predict_proba(X.iloc[test])[:, 1]
        controls = train[t[train] == 0]
        if binary:
            model = nuisance_model(seed).fit(X.iloc[controls], y[controls])
            y_if_untreated[test] = model.predict_proba(X.iloc[test])[:, 1]
        else:
            model = xgb.XGBRegressor(n_estimators=150, max_depth=3, learning_rate=0.05,
                                     subsample=0.8, random_state=seed, n_jobs=4)
            y_if_untreated[test] = model.fit(X.iloc[controls], y[controls]).predict(X.iloc[test])

    p = np.clip(p_treated, 0.01, 0.99)  # avoid extreme weights
    residual = y - y_if_untreated
    contribution = (t * residual - (1 - t) * p / (1 - p) * residual) / t.mean()
    estimate = contribution.mean()
    se = np.sqrt(np.mean((contribution - t * estimate / t.mean()) ** 2) / len(t))
    return {"estimate": estimate, "se": se, "ci_low": estimate - 1.96 * se,
            "ci_high": estimate + 1.96 * se, "p_treated": p_treated}


def save_result(path, method, estimate, ci_low, ci_high):
    """Save one method's headline result, for the comparison in notebook 7."""
    pd.DataFrame([{"method": method, "estimate": estimate, "ci_low": ci_low, "ci_high": ci_high}]
                 ).to_csv(path, index=False)
