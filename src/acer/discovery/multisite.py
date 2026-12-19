"""Bootstrap stability, per-site discovery, consensus, and comparison with an expert DAG."""

from __future__ import annotations

from collections import defaultdict

import numpy as np
import pandas as pd
from scipy import stats

from ..graph import CausalDAG
from .pc import PDAG, Background, FisherZ, pc


def bootstrap_pc(data: pd.DataFrame, bk: Background, alpha: float, max_cond: int,
                 reps: int, fraction: float, rng: np.random.Generator) -> pd.DataFrame:
    """Subsample-and-rerun PC. Returns per-pair adjacency and orientation frequencies."""
    counts = defaultdict(lambda: {"adj": 0, "ab": 0, "ba": 0, "undir": 0})
    n = len(data)
    m = max(int(fraction * n), 10)
    for _ in range(reps):
        idx = rng.choice(n, size=m, replace=False)
        g = pc(data.iloc[idx], alpha=alpha, max_cond=max_cond, background=bk)
        for u, v in g.directed:
            a, b = sorted((u, v))
            c = counts[(a, b)]
            c["adj"] += 1
            c["ab" if (u, v) == (a, b) else "ba"] += 1
        for e in g.undirected:
            a, b = sorted(e)
            counts[(a, b)]["adj"] += 1
            counts[(a, b)]["undir"] += 1
    rows = []
    for (a, b), c in counts.items():
        rows.append(dict(a=a, b=b, freq_adj=c["adj"] / reps, freq_a_to_b=c["ab"] / reps,
                         freq_b_to_a=c["ba"] / reps, freq_undirected=c["undir"] / reps))
    cols = ["a", "b", "freq_adj", "freq_a_to_b", "freq_b_to_a", "freq_undirected"]
    return pd.DataFrame(rows, columns=cols).sort_values(["a", "b"]).reset_index(drop=True)


def consensus(stab: pd.DataFrame, n_sites: int, edge_thr: float, site_thr: float) -> pd.DataFrame:
    """Combine per-site stability tables (column 'site') into a consensus edge list."""
    if stab.empty:
        return pd.DataFrame(columns=["a", "b", "n_sites_present", "frac_sites", "mean_freq_adj",
                                     "orientation", "consensus"])
    stab = stab.assign(present=stab["freq_adj"] >= edge_thr)
    g = stab.groupby(["a", "b"])
    out = g.agg(n_sites_present=("present", "sum"), mean_freq_adj=("freq_adj", "sum"),
                ab=("freq_a_to_b", "sum"), ba=("freq_b_to_a", "sum")).reset_index()
    out["mean_freq_adj"] = out["mean_freq_adj"] / n_sites  # absent sites count as 0
    out["frac_sites"] = out["n_sites_present"] / n_sites

    def orient(r):
        if r.ab > 1.5 * r.ba and r.ab > 0:
            return "->"
        if r.ba > 1.5 * r.ab and r.ba > 0:
            return "<-"
        return "--"

    out["orientation"] = out.apply(orient, axis=1)
    out["consensus"] = out["frac_sites"] >= site_thr
    return out.drop(columns=["ab", "ba"]).sort_values(["consensus", "mean_freq_adj"],
                                                      ascending=False).reset_index(drop=True)


def compare_with_expert(cons: pd.DataFrame, expert: CausalDAG, variables: list[str]) -> pd.DataFrame:
    """Classify each pair of discovery variables by expert vs consensus status."""
    rows = []
    vs = sorted(variables)
    lookup = {(r.a, r.b): r for r in cons.itertuples()}
    for i, a in enumerate(vs):
        for b in vs[i + 1:]:
            e_ab, e_ba = expert.g.has_edge(a, b), expert.g.has_edge(b, a)
            expert_status = "->" if e_ab else "<-" if e_ba else "none"
            r = lookup.get((a, b))
            found = bool(r is not None and r.consensus)
            data_status = r.orientation if found else "none"
            if expert_status == "none" and not found:
                continue
            if expert_status != "none" and found:
                verdict = "agree" if data_status in (expert_status, "--") else "orientation conflict"
            elif found:
                verdict = "data only"
            else:
                verdict = "expert only"
            rows.append(dict(a=a, b=b, expert=expert_status, data=data_status, verdict=verdict,
                             mean_freq_adj=round(float(r.mean_freq_adj), 3) if r is not None else 0.0,
                             frac_sites=round(float(r.frac_sites), 3) if r is not None else 0.0))
    return pd.DataFrame(rows)


def propose_edits(comparison: pd.DataFrame, expert: CausalDAG, tiers: dict[str, int],
                  treatment: str, outcome: str) -> pd.DataFrame:
    rows = []
    for r in comparison.itertuples():
        touches_ty = bool({r.a, r.b} & {treatment, outcome})
        if r.verdict == "data only":
            u, v = (r.a, r.b) if r.data != "<-" else (r.b, r.a)
            if r.data == "--":   # use tiers to orient, else leave to humans
                if tiers.get(r.a, 0) > tiers.get(r.b, 0):
                    u, v = r.b, r.a
            # a data-only edge may also reflect an omitted path through a latent node
            rows.append(dict(action="add", from_=u, to=v, evidence=f"consensus in {r.frac_sites:.0%} of sites, "
                             f"mean bootstrap freq {r.mean_freq_adj:.2f}", affects_adjustment=touches_ty,
                             priority="high" if touches_ty else "normal", decision="", decided_by="", reason=""))
        elif r.verdict == "expert only":
            if {r.a, r.b} == {treatment, outcome}:
                continue  # the effect under study is never proposed for removal; estimation answers it
            u, v = (r.a, r.b) if r.expert == "->" else (r.b, r.a)
            rows.append(dict(action="remove", from_=u, to=v, evidence=f"not found consistently "
                             f"(mean freq {r.mean_freq_adj:.2f}); absence of evidence is weak evidence",
                             affects_adjustment=touches_ty, priority="normal", decision="",
                             decided_by="", reason=""))
        elif r.verdict == "orientation conflict":
            u, v = (r.a, r.b) if r.data == "->" else (r.b, r.a)
            rows.append(dict(action="reverse", from_=v, to=u, evidence="data orientation disagrees with expert",
                             affects_adjustment=touches_ty, priority="high" if touches_ty else "normal",
                             decision="", decided_by="", reason=""))
    df = pd.DataFrame(rows, columns=["action", "from_", "to", "evidence", "affects_adjustment",
                                     "priority", "decision", "decided_by", "reason"])
    return df.rename(columns={"from_": "from"})


def check_implied_independencies(frames: dict[str, pd.DataFrame], implied: list[dict]) -> pd.DataFrame:
    rows = []
    for imp in implied:
        ps = {}
        for site, df in frames.items():
            cols = [imp["x"], imp["y"], *imp["given"]]
            if not set(cols) <= set(df.columns):
                continue
            t = FisherZ(df[cols].dropna())
            ps[site] = t.pvalue(imp["x"], imp["y"], imp["given"])
        if not ps:
            continue
        stat = -2 * np.sum(np.log(np.clip(list(ps.values()), 1e-300, 1)))
        p_comb = float(1 - stats.chi2.cdf(stat, 2 * len(ps)))
        rows.append(dict(x=imp["x"], y=imp["y"], given=",".join(imp["given"]), p_combined=p_comb,
                         **{f"p_{s}": round(p, 4) for s, p in ps.items()}))
    df = pd.DataFrame(rows)
    if not df.empty:
        # Holm adjustment
        order = df["p_combined"].argsort().to_numpy()
        m = len(df)
        adj = np.empty(m)
        running = 0.0
        for rank, i in enumerate(order):
            running = max(running, (m - rank) * df["p_combined"].iloc[i])
            adj[i] = min(running, 1.0)
        df["p_holm"] = adj
        df["p_combined"] = df["p_combined"].round(5)
        df["p_holm"] = df["p_holm"].round(5)
    return df


def pdag_from_consensus(cons: pd.DataFrame, nodes: list[str]) -> PDAG:
    g = PDAG(nodes=nodes)
    for r in cons[cons["consensus"]].itertuples():
        if r.orientation == "->":
            g.directed.add((r.a, r.b))
        elif r.orientation == "<-":
            g.directed.add((r.b, r.a))
        else:
            g.undirected.add(frozenset((r.a, r.b)))
    return g
