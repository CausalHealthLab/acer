"""IOD (Tillman & Spirtes 2011) on small graphs with exact population correlations."""
import itertools

import numpy as np
import pytest

from acer.discovery import iod as I
from acer.discovery.overlap import SiteSummary


def pop_summary(edges, nodes, site, keep, n=10**9, w=0.6):
    """Exact correlation matrix of a linear-Gaussian SEM, restricted to the variables in ``keep``."""
    idx = {v: i for i, v in enumerate(nodes)}
    B = np.zeros((len(nodes),) * 2)
    for a, b in edges:
        B[idx[b], idx[a]] = w
    A = np.linalg.inv(np.eye(len(nodes)) - B)
    C = A @ A.T
    k = [idx[v] for v in keep]
    S = C[np.ix_(k, k)]
    d = np.sqrt(np.diag(S))
    return SiteSummary(site, n, list(keep), S / np.outer(d, d))


def dag(nodes, edges):
    g = I.Graph(nodes, {frozenset(e) for e in edges})
    for a, b in edges:
        g.marks[(a, b)], g.marks[(b, a)] = I.ARROW, I.TAIL
    return g


def compatible(pag, true_edges):
    """True if the true DAG lies in the PAG's equivalence class: same skeleton, every arrowhead or tail
    agrees with the DAG, and the same unshielded colliders."""
    if {frozenset((a, c)) for a, c, _, _ in pag.edges()} != {frozenset(e) for e in true_edges}:
        return False
    if not all(pag.marks[(a, c)] in (I.ARROW, I.CIRCLE) and pag.marks[(c, a)] in (I.TAIL, I.CIRCLE)
               for a, c in true_edges):
        return False
    parents = {}
    for a, c in true_edges:
        parents.setdefault(c, set()).add(a)
    for z, nbz in pag.nb.items():
        for x, y in itertools.combinations(sorted(nbz), 2):
            if not pag.adj(x, y):
                in_pag = pag.marks[(x, z)] == I.ARROW and pag.marks[(y, z)] == I.ARROW
                if in_pag != ({x, y} <= parents.get(z, set())):
                    return False
    return True


COLLIDER = (["X", "Y", "Z", "W"], [("X", "Z"), ("Y", "Z"), ("Z", "W")])


def test_m_separation_basics():
    nodes, edges = COLLIDER
    g = dag(nodes, edges)
    assert I.m_separated(g, "X", "Y", ())               # collider blocks
    assert not I.m_separated(g, "X", "Y", ("Z",))       # conditioning on the collider opens
    assert not I.m_separated(g, "X", "Y", ("W",))       # ... as does a descendant of it
    assert I.m_separated(g, "X", "W", ("Z",))


def test_one_complete_site_gives_the_fci_pag():
    nodes, edges = COLLIDER
    res = I.iod([pop_summary(edges, nodes, "s1", nodes)], nodes)
    assert res.removable == [] and len(res.pags) == 1 and res.min_cost == 0
    g = res.pags[0]
    assert g.edge_str("X", "Z") == "o->" and g.edge_str("Y", "Z") == "o->" and g.edge_str("Z", "W") == "-->"


def test_never_co_measured_pair_is_ambiguous_and_truth_is_kept():
    nodes, edges = COLLIDER
    res = I.iod([pop_summary(edges, nodes, "s1", ["X", "Z", "W"]),
                 pop_summary(edges, nodes, "s2", ["Y", "Z", "W"])], nodes)
    assert res.min_cost == 0 and len(res.pags) > 1
    tab = res.edge_table().set_index(["a", "b"])
    assert tab.loc[("X", "Y"), "status"] == "ambiguous"
    assert sum(compatible(g, edges) for g in res.pags) == 1


def test_chain_split_across_sites():
    nodes, edges = ["A", "B", "C", "D"], [("A", "B"), ("B", "C"), ("C", "D")]
    res = I.iod([pop_summary(edges, nodes, "s1", ["A", "B", "C"]),
                 pop_summary(edges, nodes, "s2", ["B", "C", "D"])], nodes)
    assert res.removable == [("A", "D")] and res.min_cost == 0
    assert any(compatible(g, edges) for g in res.pags)
    for g in res.pags:                                   # every returned PAG converts to an ancestral MAG
        assert I.pag_to_mag(g) is not None


def test_true_dag_reproduces_every_site_marginal():
    nodes = ["A", "B", "C", "D", "E"]
    edges = [("A", "B"), ("A", "C"), ("B", "D"), ("C", "D"), ("D", "E")]
    keeps = [["A", "B", "D", "E"], ["A", "C", "D"], ["B", "C", "E"]]
    sites = {f"s{i}": I.site_search(pop_summary(edges, nodes, f"s{i}", k), nodes) for i, k in enumerate(keeps)}
    assert I.marginal_mismatch(dag(nodes, edges), sites)[0] == 0
    # a wrong graph (D -> E removed) does not
    assert I.marginal_mismatch(dag(nodes, edges[:-1]), sites)[0] > 0


def test_tiers_orient_edges():
    nodes, edges = ["A", "B", "C"], [("A", "B"), ("B", "C")]
    res = I.iod([pop_summary(edges, nodes, "s1", nodes)], nodes, tiers={"A": 0, "B": 1, "C": 2})
    assert len(res.pags) == 1
    assert res.pags[0].marks[("A", "B")] == I.ARROW and res.pags[0].marks[("B", "C")] == I.ARROW


def test_edge_table_without_pags_says_so():
    res = I.IODResult(["X", "Y"], [("X", "Y")], [], [("X", "Y")], 0, 0, float("nan"), [], [], {})
    assert res.edge_table()["status"].tolist() == ["no PAGs"]


def test_bad_score_rejected():
    nodes, edges = COLLIDER
    with pytest.raises(ValueError):
        I.iod([pop_summary(edges, nodes, "s1", nodes)], nodes, score="bic")
