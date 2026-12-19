"""Causal graph utilities: DAG I/O, checks, d-separation, adjustment sets.

A ``CausalDAG`` wraps a networkx DiGraph. Nodes may carry ``tier``, ``role``
and ``latent`` attributes. Latent nodes take part in d-separation but are never
offered for adjustment.
"""

from __future__ import annotations

import itertools
import json
from pathlib import Path

import networkx as nx


class GraphError(ValueError):
    pass


class CausalDAG:
    def __init__(self, g: nx.DiGraph | None = None, treatment: str | None = None,
                 outcome: str | None = None, name: str = ""):
        self.g = g if g is not None else nx.DiGraph()
        self.treatment = treatment
        self.outcome = outcome
        self.name = name

    # ---------------------------------------------------------------- I/O
    @classmethod
    def from_json(cls, path: str | Path) -> "CausalDAG":
        d = json.loads(Path(path).read_text())
        return cls.from_dict(d)

    @classmethod
    def from_dict(cls, d: dict) -> "CausalDAG":
        g = nx.DiGraph()
        for n in d["nodes"]:
            n = dict(n)
            name = n.pop("name")
            g.add_node(name, **n)
        for e in d["edges"]:
            if isinstance(e, dict):
                u, v = e["from"], e["to"]
                attrs = {k: val for k, val in e.items() if k not in ("from", "to")}
            else:
                u, v = e[0], e[1]
                attrs = {}
            for x in (u, v):
                if x not in g:
                    raise GraphError(f"Edge {u}->{v} uses undeclared node '{x}'")
            g.add_edge(u, v, **attrs)
        return cls(g, d.get("treatment"), d.get("outcome"), d.get("name", ""))

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "treatment": self.treatment,
            "outcome": self.outcome,
            "nodes": [{"name": n, **a} for n, a in self.g.nodes(data=True)],
            "edges": [{"from": u, "to": v, **a} for u, v, a in self.g.edges(data=True)],
        }

    def save(self, path: str | Path) -> None:
        Path(path).write_text(json.dumps(self.to_dict(), indent=2))

    def to_dagitty(self) -> str:
        lines = ["dag {"]
        for n, a in self.g.nodes(data=True):
            tags = []
            if n == self.treatment:
                tags.append("exposure")
            if n == self.outcome:
                tags.append("outcome")
            if a.get("latent"):
                tags.append("latent")
            lines.append(f"  {n}" + (f" [{','.join(tags)}]" if tags else ""))
        for u, v in self.g.edges():
            lines.append(f"  {u} -> {v}")
        lines.append("}")
        return "\n".join(lines)

    # ------------------------------------------------------------- checks
    @property
    def observed(self) -> set[str]:
        return {n for n, a in self.g.nodes(data=True) if not a.get("latent")}

    def tier(self, n: str):
        return self.g.nodes[n].get("tier")

    def validate(self) -> list[str]:
        """Return a list of problems (empty if the DAG is valid)."""
        problems = []
        if not nx.is_directed_acyclic_graph(self.g):
            cyc = nx.find_cycle(self.g)
            problems.append(f"Graph has a cycle: {cyc}")
        for u, v in self.g.edges():
            tu, tv = self.tier(u), self.tier(v)
            if tu is not None and tv is not None and tu > tv:
                problems.append(f"Edge {u}->{v} goes backwards in time (tier {tu} -> {tv})")
        for x in (self.treatment, self.outcome):
            if x is not None and x not in self.g:
                problems.append(f"Node '{x}' (treatment/outcome) is not in the graph")
        if self.treatment and self.outcome and self.treatment in self.g and self.outcome in self.g:
            if not nx.has_path(self.g, self.treatment, self.outcome):
                problems.append("No directed path from treatment to outcome (effect assumed zero)")
        return problems

    # ------------------------------------------------------ d-separation
    def d_separated(self, x, y, z=()) -> bool:
        x = {x} if isinstance(x, str) else set(x)
        y = {y} if isinstance(y, str) else set(y)
        return nx.is_d_separator(self.g, x, y, set(z))

    def implied_independencies(self, observed_only=True, max_cond=None) -> list[dict]:
        """Local Markov independencies: X _||_ non-descendant Y | parents(X).

        Pairs are restricted to observed nodes; the conditioning set must be
        observed too (otherwise the independence is not testable)."""
        out, seen = [], set()
        nodes = self.observed if observed_only else set(self.g.nodes)
        for x in sorted(nodes):
            pa = set(self.g.predecessors(x))
            if observed_only and not pa <= self.observed:
                continue
            if max_cond is not None and len(pa) > max_cond:
                continue
            nondesc = nodes - nx.descendants(self.g, x) - pa - {x}
            for y in sorted(nondesc):
                key = frozenset((x, y))
                if key in seen or self.g.has_edge(x, y) or self.g.has_edge(y, x):
                    continue
                if self.d_separated(x, y, pa):
                    seen.add(key)
                    out.append({"x": x, "y": y, "given": sorted(pa)})
        return out

    # --------------------------------------------------- identification
    def _check_ty(self, t, y):
        t = t or self.treatment
        y = y or self.outcome
        if t is None or y is None:
            raise GraphError("treatment and outcome must be given")
        return t, y

    def is_valid_adjustment(self, z, t=None, y=None) -> bool:
        """Generalised back-door: Z has no node on/after a proper causal path's
        descendants (forbidden set) and blocks every non-causal path."""
        t, y = self._check_ty(t, y)
        z = set(z)
        if z & self.forbidden(t, y):
            return False
        if z - self.observed:
            return False
        # proper back-door graph: remove first edges of proper causal paths
        cn = self.causal_nodes(t, y)
        g2 = self.g.copy()
        g2.remove_edges_from([(t, c) for c in list(self.g.successors(t)) if c in cn])
        return nx.is_d_separator(g2, {t}, {y}, z)

    def causal_nodes(self, t=None, y=None) -> set[str]:
        """Nodes (excluding t) on directed paths from t to y."""
        t, y = self._check_ty(t, y)
        return (nx.descendants(self.g, t) & (nx.ancestors(self.g, y) | {y}))

    def forbidden(self, t=None, y=None) -> set[str]:
        t, y = self._check_ty(t, y)
        cn = self.causal_nodes(t, y)
        forb = {t}
        for c in cn:
            forb |= nx.descendants(self.g, c) | {c}
        return forb

    def optimal_adjustment_set(self, t=None, y=None) -> set[str] | None:
        """Henckel, Perković & Maathuis (2022) O-set: pa(cn) minus forbidden.
        Asymptotically most efficient valid set among back-door sets.
        Returns None if it contains a latent node (then fall back to minimal)."""
        t, y = self._check_ty(t, y)
        cn = self.causal_nodes(t, y)
        pa = set()
        for c in cn:
            pa |= set(self.g.predecessors(c))
        o = pa - self.forbidden(t, y)
        if o - self.observed or not self.is_valid_adjustment(o, t, y):
            return None
        return o

    def minimal_adjustment_sets(self, t=None, y=None, max_size=None, limit=20) -> list[set[str]]:
        """All minimal valid adjustment sets drawn from observed, non-forbidden
        nodes (brute force by increasing size; fine for clinical DAGs < ~25 nodes)."""
        t, y = self._check_ty(t, y)
        cand = sorted(self.observed - self.forbidden(t, y) - {y})
        # only ancestors of t or y can matter
        anc = nx.ancestors(self.g, t) | nx.ancestors(self.g, y)
        cand = [c for c in cand if c in anc]
        max_size = len(cand) if max_size is None else max_size
        found: list[set[str]] = []
        for k in range(0, max_size + 1):
            for combo in itertools.combinations(cand, k):
                s = set(combo)
                if any(f <= s for f in found):
                    continue
                if self.is_valid_adjustment(s, t, y):
                    found.append(s)
                    if len(found) >= limit:
                        return found
        return found

    def all_pretreatment(self, t=None, y=None, exclude_roles=("instrument",)) -> set[str]:
        """All observed non-descendants of treatment that are ancestors of y,
        excluding instruments. Valid when there is no M-bias, not guaranteed."""
        t, y = self._check_ty(t, y)
        s = (nx.ancestors(self.g, y) - nx.descendants(self.g, t) - {t}) & self.observed
        return {v for v in s if self.g.nodes[v].get("role") not in exclude_roles}

    def blocked_paths_report(self, z, t=None, y=None, max_paths=None) -> list[dict]:
        """List undirected paths t..y and whether each is open given z.

        All paths are enumerated, then sorted: causal paths first, then open
        non-causal paths, then the rest, shortest first. ``max_paths`` caps the
        number returned after sorting."""
        t, y = self._check_ty(t, y)
        ug = self.g.to_undirected()
        out = []
        for path in nx.all_simple_paths(ug, t, y):
            causal = all(self.g.has_edge(a, b) for a, b in zip(path, path[1:]))
            sub = nx.DiGraph()
            sub.add_nodes_from(path)
            for a, b in zip(path, path[1:]):
                sub.add_edge(a, b) if self.g.has_edge(a, b) else sub.add_edge(b, a)
            # a single path is open iff no non-collider in z and every collider (or desc) in z
            open_ = True
            for i in range(1, len(path) - 1):
                a, m, b = path[i - 1], path[i], path[i + 1]
                collider = self.g.has_edge(a, m) and self.g.has_edge(b, m)
                if collider:
                    if not (({m} | nx.descendants(self.g, m)) & set(z)):
                        open_ = False
                elif m in z:
                    open_ = False
            out.append({"path": " - ".join(path), "causal": causal, "open": open_, "length": len(path) - 1})
        out.sort(key=lambda r: (not r["causal"], not r["open"], r["length"], r["path"]))
        return out[:max_paths] if max_paths else out
