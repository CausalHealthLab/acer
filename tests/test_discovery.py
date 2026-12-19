import numpy as np
import pandas as pd

from acer.discovery.pc import Background, pc


def chain_collider(n=5000, seed=0):
    r = np.random.default_rng(seed)
    a = r.normal(size=n)
    b = r.normal(size=n)
    c = a + b + r.normal(size=n)      # collider
    d = c + r.normal(size=n)          # downstream
    return pd.DataFrame(dict(a=a, b=b, c=c, d=d))


def test_pc_recovers_v_structure_and_propagates():
    g = pc(chain_collider(), alpha=0.01)
    assert ("a", "c") in g.directed and ("b", "c") in g.directed
    assert ("c", "d") in g.directed          # Meek R1
    assert not g.adjacent("a", "b")


def test_tiers_orient_edges():
    r = np.random.default_rng(1)
    x = r.normal(size=3000)
    y = x + r.normal(size=3000)
    g = pc(pd.DataFrame(dict(x=x, y=y)), background=Background(tiers={"x": 0, "y": 1}))
    assert ("x", "y") in g.directed


def test_forbidden_adjacency():
    df = chain_collider()
    bk = Background(no_adjacency={frozenset(("c", "d"))})
    g = pc(df, background=bk)
    assert not g.adjacent("c", "d")
