"""Federated causal discovery for sites that record overlapping sets of variables.

Each site shares only aggregates: its sample size and the correlation matrix of
the variables it records (``SiteSummary``). Discovery then runs causal-learn's
FCI over the *union* of variables with a custom conditional-independence test,
``OverlapFisherZ``, registered with causal-learn:

* For a test X ⫫ Y | S it uses every site that recorded X, Y and all of S, computes
  the partial correlation from that site's correlation matrix, and combines
  the site Fisher-z statistics (inverse-variance weights, n - |S| - 3).
* If no site recorded them together the test is *unavailable*. It returns p = 0
  ("not shown independent"), so no edge is ever removed for lack of data. Pairs
  that no site records together are reported as *untestable*: only background
  knowledge or the expert DAG can settle them.

This is a simple, auditable approximation to Tillman & Spirtes' ION/IOD
algorithms (2011), which instead enumerate every graph over the union of
variables that is consistent with all sites. FCI (not PC) is used because each
site lacks variables, so latent confounding is the normal case.
"""

from __future__ import annotations

import contextlib
import io
import itertools
from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import stats

from ..graph import CausalDAG

OVERLAP_TEST = "overlap_fisherz"


# ------------------------------------------------------------------ site aggregates
@dataclass
class SiteSummary:
    """What a site shares: sample size, the variables it records, their correlation matrix."""
    site: str
    n: int
    variables: list[str]
    corr: np.ndarray

    def to_dict(self) -> dict:
        return {"site": self.site, "n": self.n, "variables": self.variables,
                "corr": np.round(self.corr, 6).tolist()}

    @classmethod
    def from_dict(cls, d: dict) -> "SiteSummary":
        return cls(d["site"], int(d["n"]), list(d["variables"]), np.asarray(d["corr"], float))


def summarise_site(df: pd.DataFrame, site: str, variables: list[str]) -> SiteSummary:
    """Correlation matrix of the discovery variables a site records (complete cases)."""
    cols = [v for v in variables if v in df.columns and df[v].notna().any() and df[v].nunique() > 1]
    d = df[cols].dropna().astype(float)
    return SiteSummary(site, len(d), cols, np.corrcoef(d.to_numpy().T))


def _partial_corr(sm: SiteSummary, x: str, y: str, s: list[str]) -> float:
    idx = [sm.variables.index(v) for v in (x, y, *s)]
    inv = np.linalg.pinv(sm.corr[np.ix_(idx, idx)])
    r = -inv[0, 1] / np.sqrt(abs(inv[0, 0] * inv[1, 1]))
    return float(np.clip(r, -0.999999, 0.999999))


def combined_test(summaries: list[SiteSummary], x: str, y: str, s=()) -> dict:
    """Fisher-z test of x ⫫ y | s combined over every site that recorded all of them.

    Returns p (None if no site can run the test), the combined z statistic and the sites used."""
    s = list(s)
    need = {x, y, *s}
    use = [sm for sm in summaries if need <= set(sm.variables) and sm.n - len(s) - 3 > 0]
    if not use:
        return {"p": None, "z": None, "sites": [], "n": 0}
    w = np.array([sm.n - len(s) - 3 for sm in use], float)
    z = np.array([np.arctanh(_partial_corr(sm, x, y, s)) for sm in use])
    stat = float(np.sum(w * z) / np.sqrt(np.sum(w)))
    return {"p": float(2 * stats.norm.sf(abs(stat))), "z": stat, "sites": [sm.site for sm in use],
            "n": int(sum(sm.n for sm in use))}


def pair_coverage(summaries: list[SiteSummary], variables: list[str]) -> pd.DataFrame:
    """For each pair of variables: how many sites record both (0 = untestable)."""
    rows = []
    for a, b in itertools.combinations(sorted(variables), 2):
        sites = [sm.site for sm in summaries if {a, b} <= set(sm.variables)]
        rows.append(dict(a=a, b=b, n_sites_comeasured=len(sites), sites=",".join(sites)))
    return pd.DataFrame(rows)


# ------------------------------------------------------------------ causal-learn test
def _register():
    from causallearn.utils.cit import CIT_Base, register_ci_test

    class OverlapFisherZ(CIT_Base):
        """causal-learn CI test over overlapping site summaries (see module docstring)."""

        def __init__(self, data, summaries=None, names=None, **kwargs):
            super().__init__(data, **kwargs)
            self.check_cache_method_consistent(OVERLAP_TEST, "site-summaries")
            self.summaries, self.names = summaries, names
            self.n_available = self.n_unavailable = 0

        def __call__(self, X, Y, condition_set=None):
            Xs, Ys, cs, key = self.get_formatted_XYZ_and_cachekey(X, Y, condition_set)
            if key in self.pvalue_cache:
                return self.pvalue_cache[key]
            r = combined_test(self.summaries, self.names[Xs[0]], self.names[Ys[0]], [self.names[i] for i in cs])
            if r["p"] is None:
                self.n_unavailable += 1
                p = 0.0   # not shown independent: never remove an edge for lack of data
            else:
                self.n_available += 1
                p = r["p"]
            self.pvalue_cache[key] = p
            return p

    register_ci_test(OVERLAP_TEST, OverlapFisherZ)
    return OverlapFisherZ


OverlapFisherZ = _register()


# ------------------------------------------------------------------ FCI
_LEFT = {-1: "-", 1: "<", 2: "o"}
_RIGHT = {-1: "-", 1: ">", 2: "o"}
ORIENT = {"-->": "->", "o->": "->", "<--": "<-", "<-o": "<-", "<->": "<->",
          "o-o": "--", "---": "--", "o--": "--", "--o": "--"}


def _background(names: list[str], tiers: dict[str, int], forbidden=(), required=()):
    from causallearn.graph.GraphNode import GraphNode
    from causallearn.utils.PCUtils.BackgroundKnowledge import BackgroundKnowledge

    nodes = {n: GraphNode(n) for n in names}
    bk = BackgroundKnowledge()
    for n, t in tiers.items():
        if n in nodes and t is not None:
            bk.add_node_to_tier(nodes[n], int(t))
    for u, v in forbidden:
        if u in nodes and v in nodes:
            bk.add_forbidden_by_node(nodes[u], nodes[v])
    for u, v in required:
        if u in nodes and v in nodes:
            bk.add_required_by_node(nodes[u], nodes[v])
    return bk


def pag_edges(graph, names: list[str]) -> list[dict]:
    """Edge list from a causal-learn GeneralGraph. ``type`` is read left to right, a ... b."""
    m = graph.graph
    out = []
    for i, j in itertools.combinations(range(len(names)), 2):
        if m[i, j] == 0 and m[j, i] == 0:
            continue
        t = f"{_LEFT[int(m[i, j])]}-{_RIGHT[int(m[j, i])]}"
        a, b = names[i], names[j]
        if a > b:  # store pairs sorted, flipping the marks
            a, b = b, a
            t = f"{_LEFT[int(m[j, i])]}-{_RIGHT[int(m[i, j])]}"
        out.append({"a": a, "b": b, "type": t, "orientation": ORIENT.get(t, "--")})
    return out


def fci_overlap(summaries: list[SiteSummary], variables: list[str], tiers: dict[str, int],
                alpha: float = 0.01, max_cond: int = 3, forbidden=(), required=()) -> list[dict]:
    """Combined FCI over the union of variables; returns the PAG edge list."""
    from causallearn.search.ConstraintBased.FCI import fci

    names = list(variables)
    dummy = np.zeros((len(names) + 1, len(names)))   # FCI needs an array for its shape only
    with contextlib.redirect_stdout(io.StringIO()):   # causal-learn prints BK steps regardless of verbose
        g, _ = fci(dummy, OVERLAP_TEST, alpha, depth=max_cond,
                   background_knowledge=_background(names, tiers, forbidden, required), show_progress=False, node_names=names, verbose=False, summaries=summaries, names=names)
    return pag_edges(g, names)


def fci_site(df: pd.DataFrame, variables: list[str], tiers: dict[str, int], alpha: float = 0.01,
             max_cond: int = 3) -> list[dict]:
    """Ordinary causal-learn FCI (Fisher-z) on one site's own variables."""
    from causallearn.search.ConstraintBased.FCI import fci

    cols = [v for v in variables if v in df.columns and df[v].notna().any() and df[v].nunique() > 1]
    x = df[cols].dropna().astype(float).to_numpy()
    with contextlib.redirect_stdout(io.StringIO()):
        g, _ = fci(x, "fisherz", alpha, depth=max_cond, background_knowledge=_background(cols, tiers),
                   show_progress=False, node_names=cols, verbose=False)
    return pag_edges(g, cols)


def bootstrap_fci_overlap(frames: dict[str, pd.DataFrame], variables: list[str], tiers: dict[str, int],
                          alpha: float, max_cond: int, reps: int, fraction: float,
                          rng: np.random.Generator, forbidden=(), required=()) -> pd.DataFrame:
    """Federated subsampling: each site shares a correlation matrix of a random subsample;
    combined FCI is rerun on each set. Returns per-pair adjacency and orientation frequencies."""
    counts: dict[tuple, dict] = {}
    for _ in range(reps):
        sums = []
        for site, df in frames.items():
            m = max(int(fraction * len(df)), 10)
            sub = df.iloc[rng.choice(len(df), size=m, replace=False)]
            sums.append(summarise_site(sub, site, variables))
        edges = fci_overlap(sums, variables, tiers, alpha, max_cond, forbidden, required)
        for e in edges:
            c = counts.setdefault((e["a"], e["b"]), {"adj": 0, "->": 0, "<-": 0, "<->": 0, "--": 0})
            c["adj"] += 1
            c[e["orientation"]] += 1
    rows = [dict(a=a, b=b, freq_adj=c["adj"] / reps, freq_a_to_b=c["->"] / reps, freq_b_to_a=c["<-"] / reps,
                 freq_bidirected=c["<->"] / reps, freq_undetermined=c["--"] / reps)
            for (a, b), c in counts.items()]
    cols = ["a", "b", "freq_adj", "freq_a_to_b", "freq_b_to_a", "freq_bidirected", "freq_undetermined"]
    return pd.DataFrame(rows, columns=cols).sort_values(["a", "b"]).reset_index(drop=True)


def consensus_overlap(stab: pd.DataFrame, coverage: pd.DataFrame, edge_thr: float) -> pd.DataFrame:
    """One row per pair ever adjacent: bootstrap frequency, majority orientation, coverage."""
    cols = ["a", "b", "mean_freq_adj", "orientation", "consensus", "n_sites_comeasured", "testable"]
    if stab.empty:
        return pd.DataFrame(columns=cols)
    out = stab.merge(coverage[["a", "b", "n_sites_comeasured"]], on=["a", "b"], how="left")
    keys = {"freq_a_to_b": "->", "freq_b_to_a": "<-", "freq_bidirected": "<->", "freq_undetermined": "--"}
    out["orientation"] = out[list(keys)].idxmax(axis=1).map(keys)
    out["mean_freq_adj"] = out["freq_adj"]
    out["consensus"] = out["freq_adj"] >= edge_thr
    out["testable"] = out["n_sites_comeasured"] > 0
    return out[cols + list(keys)].sort_values(["consensus", "mean_freq_adj"], ascending=False).reset_index(drop=True)


# ------------------------------------------------------------------ comparison with the expert DAG
HIDDEN = "possible hidden cause"


def has_hidden_cause(dag: CausalDAG, a: str, b: str) -> bool:
    """True if the DAG already draws an unmeasured common cause of a and b: a latent node that
    reaches both directly or through other latent nodes only."""
    def latent_ancestors(v):
        seen, todo = set(), [v]
        while todo:
            for p in dag.g.predecessors(todo.pop()):
                if dag.g.nodes[p].get("latent") and p not in seen:
                    seen.add(p)
                    todo.append(p)
        return seen
    return bool(a in dag.g and b in dag.g and latent_ancestors(a) & latent_ancestors(b))


def expert_separation(expert: CausalDAG, a: str, b: str, candidates: list[str],
                      summaries: list[SiteSummary], max_size: int | None = None) -> tuple[list[str] | None, bool]:
    """Find a set the expert DAG says separates a and b, preferring one some site recorded
    together with a and b. Returns (set or None if the DAG says they are dependent, testable)."""
    first = None
    pool = [c for c in candidates if c not in (a, b)]
    max_size = len(pool) if max_size is None else max_size
    for k in range(0, max_size + 1):
        for z in itertools.combinations(pool, k):
            if expert.d_separated(a, b, z):
                if any({a, b, *z} <= set(sm.variables) for sm in summaries):
                    return list(z), True
                first = first if first is not None else list(z)
    return first, False


def mi_partial_corr_test(imputed: list[pd.DataFrame], a: str, b: str, given: list[str]) -> dict:
    """Model-based test of a ⫫ b | given on multiply imputed stacked data.

    Fisher-z of the partial correlation in each imputed dataset, combined by Rubin's rules.
    Unlike the federated test this can use variables no single site records together, but
    only by trusting the imputation model (relationships transport across sites)."""
    n = len(imputed[0])
    z = []
    for d in imputed:
        c = np.corrcoef(d[[a, b, *given]].to_numpy(float).T)
        inv = np.linalg.pinv(c)
        r = float(np.clip(-inv[0, 1] / np.sqrt(abs(inv[0, 0] * inv[1, 1])), -0.999999, 0.999999))
        z.append(np.arctanh(r))
    z = np.asarray(z)
    m, w = len(z), 1 / (n - len(given) - 3)
    b_var = float(z.var(ddof=1)) if m > 1 else 0.0
    t_var = w + (1 + 1 / m) * b_var
    stat = float(z.mean() / np.sqrt(t_var))
    return {"p": float(2 * stats.norm.sf(abs(stat))), "z": stat, "m": m,
            "fmi": float((1 + 1 / m) * b_var / t_var)}


def compare_overlap(cons: pd.DataFrame, expert: CausalDAG, variables: list[str], coverage: pd.DataFrame,
                    summaries: list[SiteSummary]) -> pd.DataFrame:
    """Classify each pair: agree, data only, expert only, orientation conflict, possible hidden
    cause, untestable.

    A bidirected edge (``<->``) is "possible hidden cause" whether or not the expert drew an arrow,
    unless the expert DAG already has a latent common cause of the pair. ``freq_bidirected`` is the
    share of subsamples with ``<->``, so a minority signal is visible too."""
    rows = []
    lookup = {(r.a, r.b): r for r in cons.itertuples()}
    cov = {(r.a, r.b): int(r.n_sites_comeasured) for r in coverage.itertuples()}
    observed = [v for v in variables if v in expert.observed]
    for a, b in itertools.combinations(sorted(variables), 2):
        e_ab, e_ba = expert.g.has_edge(a, b), expert.g.has_edge(b, a)
        expert_status = "->" if e_ab else "<-" if e_ba else "none"
        r = lookup.get((a, b))
        found = bool(r is not None and r.consensus)
        data = r.orientation if found else "none"
        n_cov = cov.get((a, b), 0)
        if n_cov == 0:
            verdict = "untestable"
        elif data == "<->":
            verdict = "agree" if has_hidden_cause(expert, a, b) else HIDDEN
        elif expert_status == "none" and not found:
            continue
        elif expert_status != "none" and found:
            verdict = "agree" if data in (expert_status, "--") else "orientation conflict"
        elif found:
            verdict = "data only"
        else:
            verdict = "expert only"
        sep, sep_testable = (None, None)
        if verdict == "data only":
            sep, sep_testable = expert_separation(expert, a, b, observed, summaries)
        rows.append(dict(a=a, b=b, expert=expert_status, data=data, verdict=verdict,
                         freq=round(float(r.mean_freq_adj), 3) if r is not None else 0.0,
                         freq_bidirected=round(float(r.freq_bidirected), 3) if r is not None else 0.0,
                         n_sites_comeasured=n_cov,
                         expert_sepset=",".join(sep) if sep else ("" if sep is None else "∅"),
                         sepset_testable=sep_testable))
    return pd.DataFrame(rows, columns=["a", "b", "expert", "data", "verdict", "freq", "freq_bidirected",
                                       "n_sites_comeasured",
                                       "expert_sepset", "sepset_testable"])


def propose_edits_overlap(comp: pd.DataFrame, tiers: dict[str, int], treatment: str, outcome: str,
                          imputed: list[pd.DataFrame] | None = None, alpha: float = 0.01) -> pd.DataFrame:
    """Turn the comparison into edit proposals for the gate-06 human decision.

    For an edge the data find but the expert omits, the key question is whether the expert's
    implied separation can be tested. If some site records the variables, the federated test
    decides (``sepset_testable``). If not, and imputed data are given, the separation is also
    tested on them (``mi_test_p``): model-based evidence that rests on transportability.

    A possible hidden cause becomes an ``add_latent`` proposal, never a one-way arrow. Accepting it
    adds an unmeasured common cause of the pair and leaves any expert arrow in place."""
    rows = []
    for r in comp.itertuples():
        ty = bool({r.a, r.b} & {treatment, outcome})
        base = dict(freq=r.freq, n_sites_comeasured=r.n_sites_comeasured, affects_adjustment=ty,
                    mi_test_p=np.nan, decision="", decided_by="", reason="")
        if r.verdict == "data only":
            u, v = (r.b, r.a) if r.data == "<-" else (r.a, r.b)
            if r.data == "--" and tiers.get(r.a, 0) > tiers.get(r.b, 0):
                u, v = r.b, r.a
            if r.sepset_testable:
                ev = (f"found in {r.freq:.0%} of subsamples although the expert DAG implies "
                      f"{r.a} ⫫ {r.b} | {{{r.expert_sepset}}}, a test the data can run and reject")
            elif r.expert_sepset == "":
                ev = f"found in {r.freq:.0%} of subsamples; the expert DAG itself implies {r.a} and {r.b} are dependent"
            else:
                ev = (f"found in {r.freq:.0%} of subsamples, but no site records {r.a}, {r.b} and the expert "
                      f"separating set {{{r.expert_sepset}}} together")
                sep = [] if r.expert_sepset == "∅" else r.expert_sepset.split(",")
                if imputed is not None and all(c in imputed[0].columns for c in [r.a, r.b, *sep]):
                    mt = mi_partial_corr_test(imputed, r.a, r.b, sep)
                    base["mi_test_p"] = mt["p"]
                    ev += (f"; on the imputed data the expert's separation is "
                           f"{'rejected' if mt['p'] < alpha else 'not rejected'} (p = {mt['p']:.2g}; model-based, "
                           "assumes relationships transport across sites)")
                else:
                    ev += ": retained for lack of a test, not evidence"
            strong = bool(r.sepset_testable) or (base["mi_test_p"] == base["mi_test_p"] and base["mi_test_p"] < alpha)
            rows.append(dict(action="add", from_=u, to=v, evidence=ev, sepset_testable=bool(r.sepset_testable),
                             priority="high" if ty and strong else "normal", **base))
        elif r.verdict == HIDDEN:
            u, v = (r.b, r.a) if tiers.get(r.a, 0) > tiers.get(r.b, 0) else (r.a, r.b)
            drawn = {"->": f"draws {r.a} → {r.b}", "<-": f"draws {r.b} → {r.a}"}.get(r.expert, "draws no link")
            ev = (f"{r.a} ↔ {r.b} in {r.freq_bidirected:.0%} of subsamples: a possible unmeasured common cause; "
                  f"the expert DAG {drawn}. Missed weak associations can also produce this mark, so judge it "
                  "clinically. accept = add an unmeasured common cause"
                  + (" and keep the arrow" if r.expert != "none" else "")
                  + "; if a direct arrow is the better explanation, "
                  + ("reject" if r.expert != "none" else "change `action` to add and check from/to"))
            if {r.a, r.b} == {treatment, outcome}:
                ev += ". If accepted, the effect cannot be identified by adjustment"
            rows.append(dict(action="add_latent", from_=u, to=v, evidence=ev, sepset_testable=False,
                             priority="high" if ty else "normal", **base))
        elif r.verdict == "expert only":
            if {r.a, r.b} == {treatment, outcome}:
                continue  # the effect under study is never proposed for removal
            u, v = (r.a, r.b) if r.expert == "->" else (r.b, r.a)
            rows.append(dict(action="remove", from_=u, to=v, sepset_testable=True,
                             evidence=f"adjacent in only {r.freq:.0%} of subsamples; absence of evidence is weak evidence",
                             priority="normal", **base))
        elif r.verdict == "orientation conflict":
            u, v = (r.a, r.b) if r.expert == "->" else (r.b, r.a)
            rows.append(dict(action="reverse", from_=u, to=v, sepset_testable=True,
                             evidence=f"data orientation {r.a} {r.data} {r.b} disagrees with expert",
                             priority="high" if ty else "normal", **base))
    cols = ["action", "from_", "to", "evidence", "freq", "n_sites_comeasured", "sepset_testable", "mi_test_p",
            "affects_adjustment", "priority", "decision", "decided_by", "reason"]
    return pd.DataFrame(rows, columns=cols).rename(columns={"from_": "from"})


def test_implied(summaries: list[SiteSummary], implied: list[dict]) -> pd.DataFrame:
    """Test the expert DAG's implied independencies wherever some site recorded all variables involved.
    Holm correction across the testable ones."""
    rows = []
    for imp in implied:
        r = combined_test(summaries, imp["x"], imp["y"], imp["given"])
        rows.append(dict(x=imp["x"], y=imp["y"], given=",".join(imp["given"]), testable=r["p"] is not None,
                         p=r["p"], sites=",".join(r["sites"]), n=r["n"]))
    df = pd.DataFrame(rows, columns=["x", "y", "given", "testable", "p", "sites", "n"])
    t = df[df["testable"]]
    df["p_holm"] = np.nan
    if len(t):
        order = t["p"].argsort().to_numpy()
        m, running, adj = len(t), 0.0, np.empty(len(t))
        for rank, i in enumerate(order):
            running = max(running, (m - rank) * t["p"].iloc[i])
            adj[i] = min(running, 1.0)
        df.loc[t.index, "p_holm"] = adj
    return df
