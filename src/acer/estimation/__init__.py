"""Treatment-effect estimation, using an adjustment set taken from the working DAG.

- ``estimators``: cross-fitted AIPW, IPW, g-computation and DoubleML.
- ``mi``: the same estimators on multiply imputed data (Rubin's rules).
- ``meta``: random-effects pooling of per-site estimates.
"""
