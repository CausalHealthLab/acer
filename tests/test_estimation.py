import numpy as np
import pandas as pd

from acer.estimation.estimators import aipw, gcomp, ipw
from acer.estimation.meta import random_effects
from acer.sensitivity import e_value_rr, e_values_from_rd


def confounded(n=6000, seed=0, effect=2.0):
    r = np.random.default_rng(seed)
    l = r.normal(size=n)
    a = r.binomial(1, 1 / (1 + np.exp(-1.2 * l)))
    y = effect * a + 1.5 * l + r.normal(size=n)
    return pd.DataFrame(dict(l=l, a=a, y=y))


def test_estimators_recover_continuous_effect():
    df = confounded()
    naive = df[df.a == 1].y.mean() - df[df.a == 0].y.mean()
    assert abs(naive - 2.0) > 0.5          # confounding is real
    for est in (aipw(df, "a", "y", ["l"]), ipw(df, "a", "y", ["l"]), gcomp(df, "a", "y", ["l"], n_boot=30)):
        assert est.ci_low < 2.0 < est.ci_high, est


def test_att():
    df = confounded()
    assert abs(aipw(df, "a", "y", ["l"], estimand="ATT").estimate - 2.0) < 0.15


def test_meta_homogeneous():
    m = random_effects([1.0, 1.0, 1.0], [0.1, 0.1, 0.1])
    assert m["estimate"] == 1.0 and m["tau2"] == 0 and m["I2"] == 0


def test_meta_heterogeneous():
    m = random_effects([0.0, 1.0, 2.0], [0.1, 0.1, 0.1])
    assert m["tau2"] > 0.5 and m["I2"] > 0.9


def test_e_value_known():
    assert abs(e_value_rr(3.9) - 7.26) < 0.01  # VanderWeele & Ding 2017 example
    assert e_value_rr(1.0) == 1.0
    ev = e_values_from_rd(-0.05, -0.08, -0.02, 0.2)
    assert abs(ev["rr"] - 0.75) < 1e-9 and ev["e_value_ci"] > 1
