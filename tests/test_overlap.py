"""Federated discovery over overlapping variable sets, imputation and Rubin's rules."""

import numpy as np
import pandas as pd

from acer.data.cohort import build_cohort
from acer.data.impute import impute
from acer.discovery.overlap import combined_test, fci_overlap, pair_coverage, summarise_site
from acer.estimation.mi import rubin


def chain(n, seed):
    """x -> m -> y, plus z -> y."""
    r = np.random.default_rng(seed)
    x = r.normal(size=n)
    m = x + r.normal(size=n)
    z = r.normal(size=n)
    y = m + z + r.normal(size=n)
    return pd.DataFrame(dict(x=x, m=m, z=z, y=y))


def test_combined_test_uses_only_sites_with_all_variables():
    a = chain(3000, 0)[["x", "m", "y"]]
    b = chain(3000, 1)[["m", "z", "y"]]
    sums = [summarise_site(a, "a", list("xmzy")), summarise_site(b, "b", list("xmzy"))]
    r = combined_test(sums, "x", "y", ["m"])          # only site a has x, m and y
    assert r["sites"] == ["a"] and r["p"] > 0.01      # x ⫫ y | m holds
    assert combined_test(sums, "m", "y", [])["sites"] == ["a", "b"]
    assert combined_test(sums, "x", "z", [])["p"] is None   # never recorded together


def test_untestable_pair_is_kept_and_reported():
    a = chain(4000, 0)[["x", "m", "y"]]
    b = chain(4000, 1)[["m", "z", "y"]]
    v = list("xmzy")
    sums = [summarise_site(a, "a", v), summarise_site(b, "b", v)]
    cov = pair_coverage(sums, v)
    assert cov.set_index(["a", "b"]).loc[("x", "z"), "n_sites_comeasured"] == 0
    skel = {frozenset((e["a"], e["b"])) for e in fci_overlap(sums, v, {}, 0.01, 2)}
    assert frozenset("xm") in skel and frozenset("my") in skel and frozenset("zy") in skel
    assert frozenset("xy") not in skel                 # separated by m at site a
    assert frozenset("xz") in skel                     # untestable: retained, never removed for lack of data


def test_imputation_recovers_borrowed_relationship():
    full = chain(4000, 2)
    a, b = full.iloc[:2000].copy(), full.iloc[2000:].copy()
    b["x"] = np.nan                                     # site b does not record x
    imps = impute({"a": a, "b": b}, list("xmzy"), m=5, iterations=5, seed=0)
    bx = np.mean([d.loc[d.site == "b", "x"].corr(d.loc[d.site == "b", "m"]) for d in imps])
    truth = full.iloc[2000:]["x"].corr(full.iloc[2000:]["m"])
    assert abs(bx - truth) < 0.05


def test_rubin_rules():
    r = rubin([1.0, 1.2, 0.8], [0.1, 0.1, 0.1])
    assert abs(r["estimate"] - 1.0) < 1e-12
    assert r["se"] > 0.1 and 0 < r["fmi"] < 1           # between-imputation variance adds uncertainty
    assert rubin([1.0, 1.0], [0.1, 0.1])["fmi"] == 0


def test_eligibility_rule_on_unrecorded_field_is_skipped():
    df = pd.DataFrame(dict(age=[20, 30, 15], egfr=[np.nan] * 3))
    out, flow = build_cohort(df, ["age >= 18", "egfr >= 15"], ["age"], unavailable=["egfr"])
    assert len(out) == 2 and flow[-2]["step"].startswith("not applied")
