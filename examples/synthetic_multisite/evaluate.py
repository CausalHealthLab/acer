"""Score a run against the synthetic ground truth.

Discovery: skeleton precision/recall/F1 and orientation accuracy of the
consensus graph vs ``true_dag.json`` (restricted to the discovery variables).
Inference: pooled and per-site estimates vs the true ATE in ``truth.json``.

Usage:
    python examples/synthetic_multisite/evaluate.py --run runs/demo --truth data/raw/truth.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def score_discovery(run: Path, true_dag: Path) -> dict:
    g = json.loads((run / "06_causal_discovery" / "graph_consensus.json").read_text())
    nodes = set(g["nodes"])
    truth = json.loads(true_dag.read_text())
    true_edges = {(u, v) for u, v in truth["edges"] if u in nodes and v in nodes}
    true_skel = {frozenset(e) for e in true_edges}
    found_skel = {frozenset((e["a"], e["b"])) for e in g["edges"]}
    tp = len(true_skel & found_skel)
    prec = tp / len(found_skel) if found_skel else 0.0
    rec = tp / len(true_skel) if true_skel else 0.0
    directed = [(e["a"], e["b"]) for e in g["edges"] if e["type"] == "->"]
    correct = sum(1 for e in directed if e in true_edges)
    return {
        "true_edges": len(true_skel), "found_edges": len(found_skel), "true_positive": tp,
        "skeleton_precision": round(prec, 3), "skeleton_recall": round(rec, 3),
        "skeleton_f1": round(2 * prec * rec / (prec + rec), 3) if prec + rec else 0.0,
        "oriented_edges": len(directed),
        "orientation_accuracy": round(correct / len(directed), 3) if directed else None,
        "missed": sorted("-".join(sorted(e)) for e in true_skel - found_skel),
        "spurious": sorted("-".join(sorted(e)) for e in found_skel - true_skel),
    }


def score_inference(run: Path, truth_json: Path) -> dict:
    truth = json.loads(truth_json.read_text())
    est = pd.read_csv(run / "08_estimation" / "estimates_by_site.csv")
    pooled = json.loads((run / "08_estimation" / "pooled.json").read_text())
    n = sum(v["n"] for v in truth.values())
    true_pooled = sum(v["true_ate_rd"] * v["n"] for v in truth.values()) / n
    out = {"true_pooled_ate": round(true_pooled, 5), "pooled": {}, "sites": []}
    for name, p in pooled.items():
        out["pooled"][name] = {"estimate": round(p["estimate"], 5), "bias": round(p["estimate"] - true_pooled, 5),
                               "covers_truth": p["ci_low"] <= true_pooled <= p["ci_high"]}
    for r in est.itertuples():
        t = truth[r.site]["true_ate_rd"]
        out["sites"].append({"site": r.site, "estimator": r.estimator, "estimate": round(r.estimate, 5),
                             "truth": t, "covers_truth": bool(r.ci_low <= t <= r.ci_high)})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--run", default="runs/demo")
    ap.add_argument("--truth", default="data/raw/truth.json")
    ap.add_argument("--true-dag", default=str(HERE / "true_dag.json"))
    a = ap.parse_args(argv)
    res = {"discovery": score_discovery(Path(a.run), Path(a.true_dag)),
           "inference": score_inference(Path(a.run), Path(a.truth))}
    print(json.dumps(res, indent=2))
    return res


if __name__ == "__main__":
    main()
