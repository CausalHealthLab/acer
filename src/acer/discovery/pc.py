"""PC-stable with temporal tiers and forbidden/required edges.

This is a compact, readable implementation intended for auditability. For
large graphs, latent confounding (FCI), mixed-type CI tests or score-based
methods, use ``causal-learn``.

Output is a partially directed graph: ``directed`` (u, v) pairs and
``undirected`` frozensets.
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import stats


# --------------------------------------------------------------------- CI tests
class FisherZ:
    """Gaussian conditional-independence test via partial correlation.

    Reasonable for continuous data and a common approximation for binary
    variables in large samples; prefer kernel or conditional-Gaussian tests for
    strongly non-Gaussian mixed data."""

    def __init__(self, data: pd.DataFrame):
        x = data.to_numpy(dtype=float)
        self.n = x.shape[0]
        self.names = list(data.columns)
        self.idx = {n: i for i, n in enumerate(self.names)}
        self.corr = np.corrcoef(x, rowvar=False)

    def pvalue(self, x: str, y: str, s=()) -> float:
        ids = [self.idx[x], self.idx[y]] + [self.idx[v] for v in s]
        sub = self.corr[np.ix_(ids, ids)]
        try:
            prec = np.linalg.pinv(sub)
        except np.linalg.LinAlgError:
            return 1.0
        r = -prec[0, 1] / np.sqrt(prec[0, 0] * prec[1, 1])
        r = float(np.clip(r, -0.999999, 0.999999))
        dof = self.n - len(s) - 3
        if dof <= 0:
            return 1.0
        z = 0.5 * np.log((1 + r) / (1 - r)) * np.sqrt(dof)
        return float(2 * (1 - stats.norm.cdf(abs(z))))


@dataclass
class Background:
    tiers: dict[str, int] = field(default_factory=dict)
    forbidden: set[tuple[str, str]] = field(default_factory=set)   # directed u->v forbidden
    required: set[tuple[str, str]] = field(default_factory=set)
    no_adjacency: set[frozenset] = field(default_factory=set)       # pairs never adjacent

    def allowed(self, u: str, v: str) -> bool:
        tu, tv = self.tiers.get(u), self.tiers.get(v)
        if tu is not None and tv is not None and tu > tv:
            return False
        return (u, v) not in self.forbidden


@dataclass
class PDAG:
    nodes: list[str]
    directed: set[tuple[str, str]] = field(default_factory=set)
    undirected: set[frozenset] = field(default_factory=set)
    sepsets: dict = field(default_factory=dict)

    def adjacent(self, a, b) -> bool:
        return (a, b) in self.directed or (b, a) in self.directed or frozenset((a, b)) in self.undirected

    def adj(self, a) -> set[str]:
        return {b for b in self.nodes if b != a and self.adjacent(a, b)}

    def orient(self, u, v) -> bool:
        e = frozenset((u, v))
        if e in self.undirected:
            self.undirected.discard(e)
            self.directed.add((u, v))
            return True
        return False

    def edges(self) -> list[dict]:
        out = [{"a": u, "b": v, "type": "->"} for u, v in sorted(self.directed)]
        out += [{"a": min(e), "b": max(e), "type": "--"} for e in sorted(self.undirected, key=sorted)]
        return out

    def to_dict(self) -> dict:
        return {"nodes": self.nodes, "edges": self.edges()}


def pc(data: pd.DataFrame, alpha: float = 0.01, max_cond: int = 3,
       background: Background | None = None, test_cls=FisherZ) -> PDAG:
    bk = background or Background()
    test = test_cls(data)
    nodes = list(data.columns)
    adj = {v: set(nodes) - {v} for v in nodes}
    for pair in bk.no_adjacency:
        a, b = tuple(pair)
        adj[a].discard(b)
        adj[b].discard(a)
    for u, v in itertools.permutations(nodes, 2):
        if not bk.allowed(u, v) and not bk.allowed(v, u):
            adj[u].discard(v)
            adj[v].discard(u)
    required_pairs = {frozenset(e) for e in bk.required}
    sepsets: dict[frozenset, tuple] = {}

    # ---- skeleton (PC-stable: adjacency snapshot per level)
    for level in range(0, max_cond + 1):
        snapshot = {v: set(a) for v, a in adj.items()}
        any_tested = False
        for x in nodes:
            for y in sorted(snapshot[x]):
                if y not in adj[x] or frozenset((x, y)) in required_pairs:
                    continue
                cand = snapshot[x] - {y}
                # tiered PC: do not condition on variables later than both x and y
                if bk.tiers:
                    tmax = max(bk.tiers.get(x, 99), bk.tiers.get(y, 99))
                    cand = {c for c in cand if bk.tiers.get(c, 99) <= tmax}
                if len(cand) < level:
                    continue
                any_tested = True
                for s in itertools.combinations(sorted(cand), level):
                    if test.pvalue(x, y, s) > alpha:
                        adj[x].discard(y)
                        adj[y].discard(x)
                        sepsets[frozenset((x, y))] = s
                        break
        if not any_tested:
            break

    g = PDAG(nodes=nodes, sepsets={tuple(sorted(k)): list(v) for k, v in sepsets.items()})
    for x in nodes:
        for y in adj[x]:
            if x < y:
                g.undirected.add(frozenset((x, y)))

    # ---- background orientation (tiers, forbidden, required)
    for e in list(g.undirected):
        a, b = sorted(e)
        ab, ba = bk.allowed(a, b), bk.allowed(b, a)
        if ab and not ba:
            g.orient(a, b)
        elif ba and not ab:
            g.orient(b, a)
    for u, v in bk.required:
        if frozenset((u, v)) in g.undirected:
            g.orient(u, v)

    # ---- v-structures
    for z in nodes:
        for x, y in itertools.combinations(sorted(g.adj(z)), 2):
            if g.adjacent(x, y):
                continue
            s = sepsets.get(frozenset((x, y)))
            if s is not None and z not in s:
                for a in (x, y):
                    if frozenset((a, z)) in g.undirected and bk.allowed(a, z):
                        g.orient(a, z)

    _meek(g, bk)
    return g


def _meek(g: PDAG, bk: Background) -> None:
    changed = True
    while changed:
        changed = False
        for e in list(g.undirected):
            a, b = tuple(e)
            for u, v in ((a, b), (b, a)):
                if frozenset((u, v)) not in g.undirected or not bk.allowed(u, v):
                    continue
                # R1: w -> u - v, w not adj v  => u -> v
                if any((w, u) in g.directed and not g.adjacent(w, v) for w in g.nodes if w not in (u, v)):
                    changed |= g.orient(u, v)
                    continue
                # R2: u -> w -> v and u - v => u -> v
                if any((u, w) in g.directed and (w, v) in g.directed for w in g.nodes):
                    changed |= g.orient(u, v)
                    continue
                # R3: u - w1 -> v, u - w2 -> v, w1 not adj w2 => u -> v
                ws = [w for w in g.nodes if frozenset((u, w)) in g.undirected and (w, v) in g.directed]
                if any(not g.adjacent(w1, w2) for w1, w2 in itertools.combinations(ws, 2)):
                    changed |= g.orient(u, v)
