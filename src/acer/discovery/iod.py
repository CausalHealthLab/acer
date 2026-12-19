"""Integration of Overlapping Datasets (IOD) after Tillman & Spirtes (2011).

Where :mod:`acer.discovery.overlap` returns *one* graph (a combined FCI whose untestable pairs are
kept by default), IOD returns *every* causal graph (as partial ancestral graphs, PAGs) whose
independence model agrees with what each site saw. Edges present in all of them are supported by
the data; edges present in some only are genuinely ambiguous given which variables were recorded
together.

Steps
-----
1. **Per-site search.** At each site, a PC/FCI-style adjacency search over the variables the site
   records, with Fisher-z tests on the site's correlation matrix. The site's skeleton, separating
   sets and unshielded colliders summarise what that site saw (its PAG, up to orientation rules).
2. **Union graph G.** Start complete over all variables; remove x–y if any site found them
   independent, keeping the separating set. Collider status of an unshielded triple x–z–y is read
   from separating sets found at sites that record z (those sites could have conditioned on z). If
   there are none, or they disagree (a test error somewhere), the triple is left open, as in IOD's
   set of possible immoralities.
3. **Removable edges (Rem).** An edge of G is *settled* if some site records x, y and all of x's
   (or all of y's) other neighbours in G: that site could test every candidate separating set, so
   the edge is kept. Every other edge, including pairs no site records together, may be absent in
   the true graph and is put in Rem.
4. **Candidates.** For each subset E of Rem, H = G − E. Settled unshielded triples are oriented
   from the separating sets; open ones (including every triple whose end pair was removed via E)
   are tried both ways. This is enumerated node by node as the set of arrowheads into each node.
   Time tiers add arrowheads; FCI rules R1–R3 propagate; the result is converted to a maximal
   ancestral graph (MAG; Zhang 2008).
5. **Consistency.** As in Tillman & Spirtes, a candidate is kept if, for every site, its marginal
   over the site's variables has the same adjacencies and unshielded colliders as the site found
   (:func:`marginal_mismatch`). Because tests err in finite samples, candidates are ranked by the
   number of mismatches and those with the fewest are returned (zero when the sites are mutually
   consistent). ``score="facts"`` instead weights every individual test result by its pooled log
   Bayes factor.

Simplifications (stated in the worked example): the site search conditions on subsets of current
neighbours up to ``max_k`` (no Possible-D-Sep stage); "settled" uses neighbour sets rather than
Possible-D-Sep; discriminating-path rule R4 is not applied when building candidates, so collider
status on discriminating paths comes from the MAG construction; there is no selection bias.
"""
from __future__ import annotations

import itertools
import math
from dataclasses import dataclass, field

import pandas as pd

from .overlap import SiteSummary, combined_test

ARROW, TAIL, CIRCLE = ">", "-", "o"


# ------------------------------------------------------------------ step 1: per-site search
@dataclass
class SiteResult:
    site: str
    variables: list[str]
    adjacent: set            # frozenset pairs
    sepsets: dict            # frozenset pair -> tuple S
    facts: list              # (x, y, S): every test run, plus the collider checks of unshielded triples


def site_search(sm: SiteSummary, variables: list[str], alpha: float = 0.01, max_k: int = 3,
                pool: list[SiteSummary] | None = None) -> SiteResult:
    """PC-style adjacency search over the variables one site records, recording every test as a fact.

    With ``pool`` (a list of site summaries), each test x ⫫ y | S is run on every site in ``pool``
    that records x, y and S, combined by weighted Fisher z (as in :func:`combined_test`), rather
    than on this site alone. The search is still over this site's variables, so the result is
    still that site's view of the graph, only with more power."""
    vs = [v for v in variables if v in sm.variables]
    adj = {v: set(vs) - {v} for v in vs}
    sep, facts = {}, []
    for k in range(max_k + 1):
        for x in vs:
            for y in sorted(adj[x]):
                if y not in adj[x] or len(adj[x] - {y}) < k:
                    continue
                for S in itertools.combinations(sorted(adj[x] - {y}), k):
                    p = combined_test(pool or [sm], x, y, S)["p"]
                    indep = p > alpha
                    facts.append((x, y, tuple(S)))
                    if indep:
                        adj[x].discard(y)
                        adj[y].discard(x)
                        sep[frozenset((x, y))] = tuple(S)
                        break
    pairs = {frozenset((x, y)) for x in vs for y in adj[x]}
    # collider facts from unshielded triples
    for z in vs:
        for x, y in itertools.combinations(sorted(adj[z]), 2):
            if frozenset((x, y)) in pairs:
                continue
            S = sep.get(frozenset((x, y)))
            if S is not None and z not in S:
                facts.append((x, y, tuple(sorted(set(S) | {z}))))
    return SiteResult(sm.site, vs, pairs, sep, facts)


# ------------------------------------------------------------------ graph helpers
class Graph:
    """Mixed graph with edge marks; marks[(a, b)] is the mark at b on edge a–b."""

    def __init__(self, nodes, pairs):
        self.nodes = list(nodes)
        self.marks = {}
        self.nb = {v: set() for v in self.nodes}
        for p in pairs:
            a, b = tuple(p)
            self.marks[(a, b)] = self.marks[(b, a)] = CIRCLE
            self.nb[a].add(b)
            self.nb[b].add(a)

    def copy(self):
        g = Graph.__new__(Graph)
        g.nodes, g.marks, g.nb = self.nodes, dict(self.marks), {k: set(v) for k, v in self.nb.items()}
        return g

    def adj(self, a, b):
        return b in self.nb[a]

    def set_mark(self, a, b, m) -> bool:
        """Set the mark at b on a–b. Returns False on conflict with an existing non-circle mark."""
        cur = self.marks[(a, b)]
        if cur == m:
            return True
        if cur != CIRCLE:
            return False
        self.marks[(a, b)] = m
        return True

    def edges(self):
        for a, b in itertools.combinations(self.nodes, 2):
            if self.adj(a, b):
                yield a, b, self.marks[(b, a)], self.marks[(a, b)]   # mark at a, mark at b

    def key(self):
        return tuple(sorted((a, b, ma, mb) for a, b, ma, mb in self.edges()))

    def edge_str(self, a, b):
        ma, mb = self.marks[(b, a)], self.marks[(a, b)]
        left = {ARROW: "<", TAIL: "-", CIRCLE: "o"}[ma]
        right = {ARROW: ">", TAIL: "-", CIRCLE: "o"}[mb]
        return f"{left}-{right}"


def _apply_rules(g: Graph) -> bool:
    """FCI orientation rules R1–R3 to a fixed point. False on conflict."""
    changed = True
    while changed:
        changed = False
        for b in g.nodes:
            for a in g.nb[b]:
                if g.marks[(a, b)] != ARROW:
                    continue
                for c in g.nb[b]:
                    if c == a:
                        continue
                    # R1: a *-> b o-* c, a, c non-adjacent  =>  b -> c
                    if not g.adj(a, c) and g.marks[(c, b)] == CIRCLE:
                        if not (g.set_mark(c, b, TAIL) and g.set_mark(b, c, ARROW)):
                            return False
                        changed = True
        for a in g.nodes:
            for c in g.nb[a]:
                if g.marks[(a, c)] != CIRCLE:
                    continue
                # R2: a -> b *-> c  or  a *-> b -> c, and a *-o c  =>  a *-> c
                for b in g.nb[a] & g.nb[c]:
                    ab_dir = g.marks[(a, b)] == ARROW and g.marks[(b, a)] == TAIL
                    bc_dir = g.marks[(b, c)] == ARROW and g.marks[(c, b)] == TAIL
                    if (ab_dir and g.marks[(b, c)] == ARROW) or (g.marks[(a, b)] == ARROW and bc_dir):
                        g.marks[(a, c)] = ARROW
                        changed = True
                        break
        for d in g.nodes:
            for b in g.nb[d]:
                if g.marks[(d, b)] != CIRCLE:
                    continue
                # R3: a *-> b <-* c, a *-o d o-* c, a, c non-adjacent, d *-o b  =>  d *-> b
                cand = [x for x in g.nb[b] & g.nb[d] if g.marks[(x, b)] == ARROW and g.marks[(x, d)] == CIRCLE]
                if any(not g.adj(a, c) for a, c in itertools.combinations(cand, 2)):
                    g.marks[(d, b)] = ARROW
                    changed = True
    return True


def _mcs_order(nodes, nb):
    """Maximum cardinality search order (perfect elimination order on chordal graphs, reversed)."""
    order, weight, left = [], {v: 0 for v in nodes}, set(nodes)
    while left:
        v = max(sorted(left), key=lambda u: weight[u])
        order.append(v)
        left.discard(v)
        for w in nb[v] & left:
            weight[w] += 1
    return order


def pag_to_mag(g: Graph):
    """Zhang (2008): o-> becomes ->, -o becomes ->, the o-o part is oriented without new unshielded
    colliders. Returns None if no valid MAG results."""
    m = g.copy()
    for a, b in list(itertools.combinations(m.nodes, 2)):
        if not m.adj(a, b):
            continue
        ma, mb = m.marks[(b, a)], m.marks[(a, b)]
        if ma == CIRCLE and mb != CIRCLE:
            m.marks[(b, a)] = TAIL if mb == ARROW else ARROW
        elif mb == CIRCLE and ma != CIRCLE:
            m.marks[(a, b)] = TAIL if ma == ARROW else ARROW
    circ_nb = {v: {w for w in m.nb[v] if m.marks[(v, w)] == CIRCLE and m.marks[(w, v)] == CIRCLE} for v in m.nodes}
    order = _mcs_order([v for v in m.nodes if circ_nb[v]], circ_nb)
    pos = {v: i for i, v in enumerate(order)}
    for a in order:
        for b in circ_nb[a]:
            if pos[a] < pos[b]:
                m.marks[(b, a)], m.marks[(a, b)] = TAIL, ARROW
    # no new unshielded colliders from the o-o orientation
    for z in order:
        par = [x for x in circ_nb[z] if pos[x] < pos[z]]
        for x, y in itertools.combinations(par, 2):
            if not m.adj(x, y):
                return None
    return m if _ancestral(m) else None


def _parents(m: Graph, v):
    return {u for u in m.nb[v] if m.marks[(u, v)] == ARROW and m.marks[(v, u)] == TAIL}


def _ancestors(m: Graph, vs) -> set:
    out, stack = set(vs), list(vs)
    while stack:
        v = stack.pop()
        for p in _parents(m, v):
            if p not in out:
                out.add(p)
                stack.append(p)
    return out


def _ancestral(m: Graph) -> bool:
    for v in m.nodes:
        anc = _ancestors(m, [v]) - {v}
        for u in m.nb[v]:
            # directed cycle: v -> u with u an ancestor of v
            if u in anc and m.marks[(v, u)] == ARROW and m.marks[(u, v)] == TAIL:
                return False
            # almost directed cycle: u <-> v with u an ancestor of v
            if u in anc and m.marks[(u, v)] == ARROW and m.marks[(v, u)] == ARROW:
                return False
    return True


def m_separated(m: Graph, x, y, S) -> bool:
    """m-separation in an ancestral graph by reachability over (node, arrowhead-into-node) states."""
    S = set(S)
    anc = _ancestors(m, S) if S else set()
    stack = [(w, m.marks[(x, w)] == ARROW) for w in m.nb[x]]
    seen = set(stack)
    while stack:
        z, arr_in = stack.pop()
        if z == y:
            return False
        for w in m.nb[z]:
            collider = arr_in and m.marks[(w, z)] == ARROW
            if (collider and z in anc) or (not collider and z not in S):
                st = (w, m.marks[(z, w)] == ARROW)
                if st not in seen:
                    seen.add(st)
                    stack.append(st)
    return True


# ------------------------------------------------------------------ steps 2-5
@dataclass
class IODResult:
    variables: list
    union_edges: list
    removable: list
    settled: list
    n_candidates: int
    n_valid: int
    min_cost: float                                    # mismatches (or violated weight) of the best graphs
    pags: list = field(default_factory=list)          # list of Graph (PAG-level marks)
    violations: list = field(default_factory=list)    # mismatches (or violated facts) of the best PAG
    sites: dict = field(default_factory=dict)
    conflicts: list = field(default_factory=list)     # (node, collider pairs, non-collider pairs) that clashed
    costs: list = field(default_factory=list)         # score of each PAG in ``pags``
    facts: list = field(default_factory=list)         # score="facts" only: (x, y, S, independent, weight, p)

    def edge_table(self) -> pd.DataFrame:
        """For every pair ever in the union graph: share of consistent PAGs with the edge, and marks."""
        rows = []
        n = len(self.pags)
        for a, b in sorted(map(tuple, map(sorted, self.union_edges))):
            kinds = {}
            for g in self.pags:
                if g.adj(a, b):
                    s = g.edge_str(a, b)
                    kinds[s] = kinds.get(s, 0) + 1
            present = sum(kinds.values())
            rows.append(dict(a=a, b=b, in_rem=frozenset((a, b)) in {frozenset(e) for e in self.removable},
                             present_in=present, of=n, share=present / n if n else float("nan"),
                             status=("no PAGs" if n == 0 else "always" if present == n
                                     else "never" if present == 0 else "ambiguous"),
                             marks="; ".join(f"{k} ×{v}" for k, v in sorted(kinds.items(), key=lambda t: -t[1]))))
        return pd.DataFrame(rows)


def _violations(m: Graph, facts, limit):
    """Total weight of facts the MAG contradicts (stops early once above ``limit``)."""
    cost, bad = 0.0, []
    for f in facts:
        x, y, S, indep, w = f[:5]
        if m_separated(m, x, y, S) != indep:
            bad.append(f)
            cost += w
            if cost > limit:
                break
    return cost, bad


def marginal_mismatch(m: Graph, sites: dict, limit=float("inf")):
    """Tillman & Spirtes' consistency check: does the MAG's marginal over each site's variables have
    the site's adjacencies and unshielded colliders?

    Adjacency in the marginal uses Richardson & Spirtes (2002, Thm 4.2): x and y are non-adjacent in the
    marginal over V_i iff they are m-separated by (An({x, y}) ∩ V_i) minus {x, y}. Marks in a marginal
    follow ancestry, so z is a collider on x *-* z *-* y iff z is an ancestor of neither x nor y.
    Returns (number of mismatches, list of them)."""
    anc_cache = {}

    def anc(vs):
        k = frozenset(vs)
        if k not in anc_cache:
            anc_cache[k] = _ancestors(m, vs)
        return anc_cache[k]

    bad = []
    for s, r in sites.items():
        vi = set(r.variables)
        for x, y in itertools.combinations(r.variables, 2):
            D = (anc([x, y]) & vi) - {x, y}
            marg_adj = not m_separated(m, x, y, D)
            site_adj = frozenset((x, y)) in r.adjacent
            if marg_adj != site_adj:
                bad.append((s, "adjacency", x, y, site_adj))
                if len(bad) > limit:
                    return len(bad), bad
        for z in r.variables:
            nbz = sorted(v for v in r.variables if frozenset((v, z)) in r.adjacent)
            for x, y in itertools.combinations(nbz, 2):
                p = frozenset((x, y))
                if p in r.adjacent or p not in r.sepsets:
                    continue
                site_coll = z not in r.sepsets[p]
                marg_coll = z not in anc([x]) and z not in anc([y])
                if site_coll != marg_coll:
                    bad.append((s, "collider", x, z, y, site_coll))
                    if len(bad) > limit:
                        return len(bad), bad
    return len(bad), bad


def iod(summaries: list[SiteSummary], variables: list[str], tiers: dict | None = None,
        alpha: float = 0.01, max_k: int = 3, max_rem: int = 14, max_candidates: int = 2_000_000,
        tolerance: float = 0.0, score: str = "pag", pool_tests: bool = False) -> IODResult:
    """Run IOD and return the PAGs that best agree with the sites.

    ``score="pag"`` (default, as in Tillman & Spirtes): count sites' adjacencies and unshielded colliders
    that a candidate's marginal fails to reproduce. ``score="facts"``: total log-Bayes-factor weight of
    every individual test result the candidate contradicts (stricter, and sensitive to weak effects).
    Candidates within ``tolerance`` of the best score are kept.

    ``pool_tests=True`` runs each site's tests on every site that records the variables
    involved (more power, assumes the sites share one causal structure, which IOD assumes anyway).
    ``pool_tests=False`` (default) is the original per-dataset IOD."""
    if score not in ("pag", "facts"):
        raise ValueError("score must be 'pag' or 'facts'")
    tiers = tiers or {}
    sites = {sm.site: site_search(sm, variables, alpha, max_k, pool=summaries if pool_tests else None)
             for sm in summaries}
    recorded = {s: set(r.variables) for s, r in sites.items()}

    G = {frozenset(p) for p in itertools.combinations(variables, 2)}
    sep = {}
    for r in sites.values():
        for p, S in r.sepsets.items():
            G.discard(p)
            sep.setdefault(p, []).append((r.site, set(S)))
    nb = {v: {w for e in G if v in e for w in e if w != v} for v in variables}
    rem, settled = [], []
    for e in sorted(G, key=sorted):
        x, y = sorted(e)
        ok = any({x, y} <= recorded[s] and ((nb[x] - {y}) <= recorded[s] or (nb[y] - {x}) <= recorded[s])
                 for s in sites)
        (settled if ok else rem).append((x, y))
    if len(rem) > max_rem:
        raise ValueError(f"{len(rem)} removable edges: 2^{len(rem)} skeletons exceeds max_rem={max_rem}")

    # facts: every (x, y, S) tested at any site, re-tested on all sites that record x, y and S
    # (pooled Fisher-z), weighted by the BIC approximation to the log Bayes factor,
    # |z^2/2 - log(n)/2| (Claassen & Heskes 2012; Hyttinen et al. 2014)
    facts, seen = [], set()
    for r in (sites.values() if score == "facts" else []):
        for x, y, S in r.facts:
            k = (frozenset((x, y)), frozenset(S))
            if k in seen:
                continue
            seen.add(k)
            res = combined_test(summaries, x, y, S)
            lbf = res["z"] ** 2 / 2 - math.log(res["n"]) / 2
            facts.append((x, y, tuple(S), res["p"] > alpha, abs(lbf), res["p"]))
    facts.sort(key=lambda f: -f[4])     # strongest evidence first, for early exit

    best, kept, kept_viol = None, {}, {}
    n_cand = n_valid = 0
    conflicts = set()
    for r in range(len(rem) + 1):
        for E in itertools.combinations(rem, r):
            removed = {frozenset(e) for e in E}
            H = G - removed
            base = Graph(variables, H)
            ok = True
            for a, b, _, _ in list(base.edges()):
                ta, tb = tiers.get(a), tiers.get(b)
                if ta is not None and tb is not None and ta != tb:
                    later, earlier = (b, a) if ta < tb else (a, b)
                    ok &= base.set_mark(earlier, later, ARROW)
            if not ok:
                continue
            # Arrowheads into z arise only from tiers and from colliders centred on z, so the
            # collider choices can be enumerated node by node as the set of arrowheads into z.
            per_node = []
            for z in variables:
                nbz = sorted(base.nb[z])
                forced = {x for x in nbz if base.marks[(x, z)] == ARROW}
                coll_pairs, noncoll_pairs, amb_pairs = [], [], []
                for x, y in itertools.combinations(nbz, 2):
                    if base.adj(x, y):
                        continue
                    p = frozenset((x, y))
                    # collider status is read only from separating sets found at sites that record z
                    # (those sites could have conditioned on z); otherwise it is left open
                    verdicts = {z not in S for s, S in sep.get(p, []) if z in recorded[s]}
                    if p in removed or len(verdicts) != 1:
                        amb_pairs.append(p)
                    elif verdicts.pop():
                        coll_pairs.append(p)
                    else:
                        noncoll_pairs.append(p)
                clash = any(p <= forced.union(*coll_pairs) for p in noncoll_pairs)
                if clash:
                    # separating sets disagree about z (a test error somewhere): leave every
                    # triple at z open and let the fit to all facts decide
                    conflicts.add((z, tuple(sorted(tuple(sorted(p)) for p in coll_pairs)),
                                   tuple(sorted(tuple(sorted(p)) for p in noncoll_pairs))))
                    amb_pairs += coll_pairs + noncoll_pairs
                    coll_pairs, noncoll_pairs = [], []
                for p in coll_pairs:
                    forced |= p
                free = [x for x in nbz if x not in forced and any(x in p for p in amb_pairs)]
                opts = []
                for r2 in range(len(free) + 1):
                    for extra in itertools.combinations(free, r2):
                        A = forced | set(extra)
                        if any(p <= A for p in noncoll_pairs):
                            continue
                        # every added arrowhead must come from an ambiguous triple chosen as a collider
                        if any(not any(x in p and p <= A for p in amb_pairs) for x in extra):
                            continue
                        opts.append(frozenset(A))
                if not opts:
                    break
                per_node.append((z, opts, coll_pairs + noncoll_pairs + amb_pairs))
            else:
                for combo in itertools.product(*[o for _, o, _ in per_node]):
                    n_cand += 1
                    if n_cand > max_candidates:
                        raise ValueError(f"more than {max_candidates} candidates")
                    g = base.copy()
                    for (z, _, _), A in zip(per_node, combo):
                        for x in A:
                            g.marks[(x, z)] = ARROW
                    if not _apply_rules(g):
                        continue
                    # the rules must not create a collider at an unshielded triple that was not chosen
                    if any(p <= {x for x in g.nb[z] if g.marks[(x, z)] == ARROW} and not p <= A
                           for (z, _, pairs), A in zip(per_node, combo) for p in pairs):
                        continue
                    m = pag_to_mag(g)
                    if m is None:
                        continue
                    n_valid += 1
                    limit = (best + tolerance + 1e-9) if best is not None else float("inf")
                    cost, bad = (marginal_mismatch(m, sites, limit) if score == "pag"
                                 else _violations(m, facts, limit))
                    if best is not None and cost > best + tolerance + 1e-9:
                        continue
                    if best is None or cost < best:
                        best = cost
                        kept = {k: v for k, v in kept.items() if kept_viol[k] <= best + tolerance + 1e-9}
                        kept_viol = {k: kept_viol[k] for k in kept}
                    k = g.key()
                    if k not in kept:
                        kept[k], kept_viol[k] = g, cost
    order = sorted((k for k in kept if kept_viol[k] <= (best or 0) + tolerance + 1e-9), key=lambda k: kept_viol[k])
    pags = [kept[k] for k in order]
    costs = [kept_viol[k] for k in order]
    viol = []
    if pags:
        m0 = pag_to_mag(pags[0])
        viol = (marginal_mismatch(m0, sites)[1] if score == "pag" else _violations(m0, facts, float("inf"))[1])
    return IODResult(variables, [tuple(sorted(e)) for e in G], rem, settled, n_cand, n_valid,
                     best if best is not None else float("nan"), pags, viol, sites, sorted(conflicts), costs, facts)
