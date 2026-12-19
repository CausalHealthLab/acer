from pathlib import Path

from acer.graph import CausalDAG

EX = Path(__file__).resolve().parents[1] / "examples" / "synthetic_multisite"


def dag(edges, t="A", y="Y", latent=()):
    nodes = sorted({n for e in edges for n in e})
    return CausalDAG.from_dict({"treatment": t, "outcome": y,
                                "nodes": [{"name": n, "latent": n in latent} for n in nodes],
                                "edges": [list(e) for e in edges]})


def test_confounder_must_be_adjusted():
    g = dag([("L", "A"), ("L", "Y"), ("A", "Y")])
    assert not g.is_valid_adjustment(set())
    assert g.is_valid_adjustment({"L"})
    assert g.optimal_adjustment_set() == {"L"}


def test_mediator_and_collider_are_forbidden():
    g = dag([("A", "M"), ("M", "Y"), ("A", "C"), ("Y", "C"), ("L", "A"), ("L", "Y")])
    assert not g.is_valid_adjustment({"L", "M"})
    assert not g.is_valid_adjustment({"L", "C"})
    assert g.minimal_adjustment_sets() == [{"L"}]


def test_m_bias():
    # A <- U1 -> M <- U2 -> Y : adjusting for M opens a path
    g = dag([("U1", "A"), ("U1", "M"), ("U2", "M"), ("U2", "Y"), ("A", "Y")])
    assert g.is_valid_adjustment(set())
    assert not g.is_valid_adjustment({"M"})


def test_latent_confounder_not_identified():
    g = dag([("U", "A"), ("U", "Y"), ("A", "Y")], latent=("U",))
    assert g.minimal_adjustment_sets() == []
    assert g.optimal_adjustment_set() is None


def test_precision_variable_in_optimal_set():
    g = dag([("L", "A"), ("L", "Y"), ("P", "Y"), ("A", "Y"), ("I", "A")])
    assert g.optimal_adjustment_set() == {"L", "P"}  # instrument I excluded, precision P included


def test_tier_violation_detected():
    g = CausalDAG.from_dict({"nodes": [{"name": "Y", "tier": 4}, {"name": "X", "tier": 1}],
                             "edges": [["Y", "X"]]})
    assert any("backwards" in p for p in g.validate())


def test_example_expert_dag_valid():
    g = CausalDAG.from_json(EX / "expert_dag.json")
    assert g.validate() == []
    assert "frailty" not in g.optimal_adjustment_set()
    assert g.to_dagitty().startswith("dag {")
