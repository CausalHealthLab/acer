"""Federated discovery over overlapping variable sets, imputation and Rubin's rules."""

import numpy as np
import pandas as pd

from acer.data.cohort import build_cohort
from acer.data.impute import impute
from acer.discovery.overlap import (HIDDEN, combined_test, compare_overlap, consensus_overlap, fci_overlap,
                                    has_hidden_cause, pair_coverage, propose_edits_overlap, summarise_site)
from acer.estimation.mi import rubin
from acer.graph import CausalDAG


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


# ---------------------------------------------------------------- possible hidden common causes
def _dag(edges, latent=()):
    nodes = sorted({v for e in edges for v in e} | {"x", "a", "y"})
    return CausalDAG.from_dict({"treatment": "a", "outcome": "y", "edges": edges,
                                "nodes": [{"name": n, "latent": n in latent} for n in nodes]})


def _compare(expert, pair, bidirected, forward=0.0):
    """Comparison and edits when discovery finds one edge with the given orientation shares."""
    variables = ["a", "x", "y"]
    r = np.random.default_rng(0)
    sums = [summarise_site(pd.DataFrame(r.normal(size=(50, 3)), columns=variables), "s", variables)]
    cov = pair_coverage(sums, variables)
    stab = pd.DataFrame([dict(a=pair[0], b=pair[1], freq_adj=1.0, freq_a_to_b=forward, freq_b_to_a=0.0,
                              freq_bidirected=bidirected, freq_undetermined=0.0)])
    comp = compare_overlap(consensus_overlap(stab, cov, 0.6), expert, variables, cov, sums)
    edits = propose_edits_overlap(comp, {"x": 1, "a": 2, "y": 4}, "a", "y")
    row = comp.set_index(["a", "b"]).loc[pair]
    return row, edits[(edits["from"].isin(pair)) & (edits["to"].isin(pair))]


def test_bidirected_edge_is_flagged_even_where_the_expert_drew_an_arrow():
    row, edits = _compare(_dag([("x", "a"), ("x", "y"), ("a", "y")]), ("a", "x"), 1.0)
    assert row.verdict == HIDDEN
    e = edits.iloc[0]
    assert (e.action, e["from"], e.to, e.decision) == ("add_latent", "x", "a", "")
    assert "keep the arrow" in e.evidence


def test_bidirected_edge_is_never_proposed_as_a_one_way_arrow():
    row, edits = _compare(_dag([("x", "a"), ("a", "y")]), ("x", "y"), 1.0)
    assert row.verdict == HIDDEN and list(edits.action) == ["add_latent"]


def test_bidirected_treatment_outcome_is_high_priority_and_minority_share_is_kept():
    expert = _dag([("x", "a"), ("x", "y"), ("a", "y")])
    row, edits = _compare(expert, ("a", "y"), 1.0)
    assert edits.iloc[0].priority == "high" and "cannot be identified" in edits.iloc[0].evidence
    row, edits = _compare(expert, ("a", "y"), 0.4, forward=0.6)
    assert row.verdict == "agree" and row.freq_bidirected == 0.4 and edits.empty


def test_bidirected_edge_agrees_when_the_expert_already_drew_the_hidden_cause():
    expert = _dag([("u", "x"), ("u", "y"), ("x", "a"), ("a", "y")], latent=("u",))
    assert has_hidden_cause(expert, "x", "y") and not has_hidden_cause(expert, "x", "a")
    row, edits = _compare(expert, ("x", "y"), 1.0)
    assert row.verdict == "agree" and edits.empty
