"""Exploratory discovery cross-checks with other libraries, on one imputed stacked dataset.

These run on *imputed* data, so edges into imputed fields partly reflect the imputation
model. They are labelled exploratory: agreement with the FCI result raises confidence,
and disagreement is reported, not resolved silently.

* ``ges``: causal-learn GES (BIC score) → CPDAG
* ``notears``: gcastle NOTEARS (linear, continuous optimisation) → DAG
* ``lingam``: lingam DirectLiNGAM (assumes non-Gaussian noise) → DAG
"""

from __future__ import annotations

import contextlib
import io

import numpy as np
import pandas as pd


def _ges(x: np.ndarray, names: list[str]) -> list[tuple[str, str, str]]:
    from causallearn.search.ScoreBased.GES import ges

    with contextlib.redirect_stdout(io.StringIO()):
        g = ges(x, score_func="local_score_BIC")["G"].graph
    out = []
    for i in range(len(names)):
        for j in range(i + 1, len(names)):
            if g[j, i] == 1 and g[i, j] == -1:
                out.append((names[i], names[j], "->"))
            elif g[i, j] == 1 and g[j, i] == -1:
                out.append((names[j], names[i], "->"))
            elif g[i, j] == -1 and g[j, i] == -1:
                out.append((names[i], names[j], "--"))
    return out


def _notears(x: np.ndarray, names: list[str]) -> list[tuple[str, str, str]]:
    import logging

    logging.disable(logging.INFO)   # gcastle logs every optimisation step at INFO
    try:
        from castle.algorithms import Notears

        m = Notears(w_threshold=0.1)
        with contextlib.redirect_stdout(io.StringIO()):
            m.learn(x)
    finally:
        logging.disable(logging.NOTSET)
    a = np.asarray(m.causal_matrix)
    return [(names[i], names[j], "->") for i in range(len(names)) for j in range(len(names)) if a[i, j]]


def _lingam(x: np.ndarray, names: list[str], seed: int) -> list[tuple[str, str, str]]:
    import lingam

    m = lingam.DirectLiNGAM(random_state=seed).fit(x)
    b = m.adjacency_matrix_   # b[j, i] != 0 means i -> j
    return [(names[i], names[j], "->") for i in range(len(names)) for j in range(len(names))
            if i != j and abs(b[j, i]) > 0.05]


def run_cross_checks(data: pd.DataFrame, methods: list[str], max_rows: int, seed: int,
                     fci_consensus: pd.DataFrame) -> pd.DataFrame:
    """Run each method on a standardised random subsample and compare skeletons with the FCI consensus."""
    rng = np.random.default_rng(seed)
    d = data.dropna()
    if len(d) > max_rows:
        d = d.iloc[rng.choice(len(d), size=max_rows, replace=False)]
    names = list(d.columns)
    x = d.to_numpy(float)
    x = (x - x.mean(0)) / x.std(0)
    ref = {frozenset((r.a, r.b)) for r in fci_consensus.itertuples()}
    runners = {"ges": lambda: _ges(x, names), "notears": lambda: _notears(x, names),
               "lingam": lambda: _lingam(x, names, seed)}
    rows = []
    for meth in methods:
        try:
            edges = runners[meth]()
            sk = {frozenset((u, v)) for u, v, _ in edges}
            jac = len(sk & ref) / len(sk | ref) if sk | ref else 1.0
            rows.append(dict(method=meth, n_rows=len(d), n_edges=len(sk), jaccard_vs_fci=round(jac, 3),
                             only_in_method=", ".join(sorted("–".join(sorted(e)) for e in sk - ref)),
                             only_in_fci=", ".join(sorted("–".join(sorted(e)) for e in ref - sk)),
                             edges=", ".join(f"{u}{'→' if t == '->' else '–'}{v}" for u, v, t in edges), error=""))
        except Exception as exc:   # an optional library missing or failing must not stop the stage
            rows.append(dict(method=meth, n_rows=len(d), n_edges=0, jaccard_vs_fci=float("nan"), only_in_method="",
                             only_in_fci="", edges="", error=f"{type(exc).__name__}: {exc}"))
    return pd.DataFrame(rows)
