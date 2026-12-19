"""Shared set-up for the ACER worked-example notebooks.

Each notebook calls :func:`prepare` once. It moves the working directory to the
repository root (so the paths in the study config resolve), makes sure the
synthetic three-site data exist, and gives the notebook its own run folder
under ``runs/notebooks/<run_id>`` so notebooks never overwrite each other.

:func:`approve_upstream` runs and demo-approves every stage before the one a
notebook teaches. Demo approval is for SYNTHETIC DATA ONLY: every sign-off it
writes is recorded as ``AUTO-DEMO``, exactly as ``acer run --auto-approve-demo``.
"""

from __future__ import annotations

import json
import os
import shutil
from pathlib import Path

import matplotlib.pyplot as plt
from IPython.display import Markdown, display

# Okabe-Ito colour-blind-safe palette
PALETTE = ["#0072B2", "#E69F00", "#009E73", "#D55E00", "#CC79A7", "#56B4E9", "#F0E442", "#000000"]
SITE_COLOURS = {"site_a": PALETTE[0], "site_b": PALETTE[1], "site_c": PALETTE[2], "site_d": PALETTE[4],
                "pooled": PALETTE[7], "stacked": PALETTE[3]}

CONFIG = Path("examples/synthetic_multisite/project.yaml")
RAW_DIR = Path("data/raw")
RUNS_DIR = Path("runs/notebooks")
FIG_DIR = Path("notebooks/outputs")
DATA_SEED = 11


def _find_root() -> Path:
    here = Path.cwd().resolve()
    for p in (here, *here.parents):
        if (p / "pyproject.toml").exists() and (p / "src" / "acer").exists():
            return p
    raise RuntimeError("Run the notebook from inside the ACER repository")


def prepare(run_id: str, fresh: bool = True):
    """Set up a clean, self-contained run for one notebook; return its RunContext."""
    from acer.config import load_config
    from acer.run import RunContext

    os.chdir(_find_root())
    if not (RAW_DIR / "truth.json").exists():
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "generate_data", "examples/synthetic_multisite/generate_data.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.main(["--out", str(RAW_DIR), "--seed", str(DATA_SEED)])
    cfg = load_config(CONFIG)
    cfg.raw["project"]["run_id"] = run_id
    cfg.raw["project"]["output_dir"] = str(RUNS_DIR)
    if fresh and cfg.run_dir.exists():
        shutil.rmtree(cfg.run_dir)
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 110, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.prop_cycle": plt.cycler(color=PALETTE)})
    import logging
    import warnings
    warnings.filterwarnings("ignore", module="dowhy")
    warnings.filterwarnings("ignore", category=FutureWarning)
    logging.getLogger("dowhy").setLevel(logging.ERROR)
    return RunContext(cfg)


def approve_upstream(ctx, stage: str) -> list[str]:
    """Run and demo-approve every stage before ``stage``. Synthetic data only."""
    from acer.pipeline import demo_decide_edits, run_stage
    from acer.run import DEMO_SIGNER, STAGES

    done = []
    for s in STAGES:
        if s >= stage:
            break
        run_stage(ctx, s)
        if s == "06":
            demo_decide_edits(ctx)
        ctx.signoff(s, DEMO_SIGNER, "approve", "auto-approved in demo mode (synthetic data only)", "demo")
        done.append(f"{s} {STAGES[s]}: {ctx.gate_status(s)}")
    return done


def show_file(path) -> None:
    """Render a Markdown artefact (gate request, report) inline."""
    display(Markdown(Path(path).read_text()))


def truth() -> dict:
    """True site-level average treatment effects written by the data generator."""
    return json.loads((RAW_DIR / "truth.json").read_text())


def draw_dag(dag, ax, highlight=(), dashed=()):
    """Draw a CausalDAG left to right by time tier.

    ``highlight`` edges are drawn in vermilion (e.g. edges found by discovery),
    ``dashed`` edges dashed (e.g. edges the expert omitted). Latent nodes are grey.
    """
    import networkx as nx

    g = dag.g.copy()
    for u, v in dashed:
        if not g.has_edge(u, v):
            g.add_edge(u, v)
    tiers: dict[int, list[str]] = {}
    for n in g.nodes:
        tiers.setdefault(int(g.nodes[n].get("tier", 0) or 0), []).append(n)
    pos = {}
    for t, nodes in tiers.items():
        nodes = sorted(nodes)
        for i, n in enumerate(nodes):
            pos[n] = (t, (len(nodes) - 1) / 2 - i)
    hl, ds = set(map(tuple, highlight)), set(map(tuple, dashed))
    plain = [e for e in g.edges if e not in hl and e not in ds]
    nx.draw_networkx_edges(g, pos, edgelist=plain, ax=ax, edge_color="#999999", arrowsize=12,
                           node_size=1600, connectionstyle="arc3,rad=0.08")
    nx.draw_networkx_edges(g, pos, edgelist=[e for e in g.edges if e in hl], ax=ax, edge_color=PALETTE[3],
                           width=2.2, arrowsize=14, node_size=1600, connectionstyle="arc3,rad=0.08")
    nx.draw_networkx_edges(g, pos, edgelist=[e for e in g.edges if e in ds], ax=ax, edge_color=PALETTE[3],
                           width=2.0, style="dashed", arrowsize=14, node_size=1600,
                           connectionstyle="arc3,rad=0.08")
    colours = []
    for n in g.nodes:
        if g.nodes[n].get("latent"):
            colours.append("#DDDDDD")
        elif n == dag.treatment:
            colours.append(PALETTE[1])
        elif n == dag.outcome:
            colours.append(PALETTE[5])
        else:
            colours.append("#F2F2F2")
    nx.draw_networkx_nodes(g, pos, ax=ax, node_color=colours, node_size=1600, edgecolors="#555555")
    nx.draw_networkx_labels(g, pos, ax=ax, font_size=7)
    ax.set_xticks(sorted(tiers))
    ax.set_xticklabels([f"tier {t}" for t in sorted(tiers)])
    ax.tick_params(axis="x", length=0)
    ax.set_yticks([])
    ax.spines[["left", "bottom"]].set_visible(False)
    ax.set_xlabel("Time tier (0 fixed, 1 baseline, 2 treatment, 3 post-treatment, 4 outcome)")


def forest(ax, rows, xlabel, truth=None, null=0.0):
    """Forest plot. ``rows``: list of dicts with label, estimate, ci_low, ci_high and optional
    colour / marker; ``truth``: optional dict label -> true value (drawn as an open diamond)."""
    labels = [r["label"] for r in rows]
    ys = list(range(len(rows)))[::-1]
    for y, r in zip(ys, rows):
        c = r.get("colour", PALETTE[0])
        ax.errorbar(r["estimate"], y, xerr=[[r["estimate"] - r["ci_low"]], [r["ci_high"] - r["estimate"]]],
                    fmt=r.get("marker", "s"), color=c, capsize=3, ms=6, label="_nolegend_")
        if truth and r["label"] in truth:
            ax.plot(truth[r["label"]], y, "D", mfc="none", mec="#000000", ms=8, label="_nolegend_")
    ax.axvline(null, color="#777777", lw=0.8, ls=":")
    ax.set_yticks(ys)
    ax.set_yticklabels(labels)
    ax.set_xlabel(xlabel)
    if truth:
        ax.plot([], [], "s", color="#555555", label="estimate (95% CI)")
        ax.plot([], [], "D", mfc="none", mec="#000000", label="true value (synthetic)")
        ax.legend(frameon=False, loc="best", fontsize=8)


def savefig(fig, name: str) -> Path:
    """Save a figure as 300 dpi PNG in notebooks/outputs/."""
    p = FIG_DIR / f"{name}.png"
    fig.savefig(p, dpi=300, bbox_inches="tight")
    return p
