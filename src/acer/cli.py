"""Command-line interface: ``acer run | stage | status | signoff | dag | guide``."""

from __future__ import annotations

import argparse
import sys

from .config import load_config
from .graph import CausalDAG
from .pipeline import run_all, run_stage
from .run import STAGES, GateError, RunContext


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="acer", description="Agentic Engine for Causal Research")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def add_cfg(p):
        p.add_argument("--config", "-c", default="config/project.yaml")

    p = sub.add_parser("run", help="Run stages in order, stopping at each human gate")
    add_cfg(p)
    p.add_argument("--from", dest="start", default="01")
    p.add_argument("--to", dest="stop", default="10")
    p.add_argument("--auto-approve-demo", action="store_true",
                   help="Auto-approve every gate (SYNTHETIC DATA ONLY; flagged in all outputs)")

    p = sub.add_parser("stage", help="Run one stage")
    add_cfg(p)
    p.add_argument("stage")
    p.add_argument("--force", action="store_true", help="Run even if the previous gate is not approved")

    p = sub.add_parser("status", help="Show gate status of every stage")
    add_cfg(p)

    p = sub.add_parser("signoff", help="Record a human gate decision")
    add_cfg(p)
    p.add_argument("stage")
    p.add_argument("--by", required=True)
    p.add_argument("--role", default="")
    p.add_argument("--decision", required=True, choices=["approve", "revise", "stop"])
    p.add_argument("--note", default="")

    p = sub.add_parser("dag", help="DAG utilities")
    p.add_argument("action", choices=["validate", "export", "adjust"])
    p.add_argument("path")
    p.add_argument("--treatment")
    p.add_argument("--outcome")

    p = sub.add_parser("guide", help="List, show or copy the guidance for people and AI agents "
                                     "(AGENTS.md, CLAUDE.md, docs/, templates/)")
    p.add_argument("action", nargs="?", default="list", choices=["list", "show", "copy"])
    p.add_argument("target", nargs="?", default=None,
                   help="show: a file, e.g. AGENTS.md or docs/notebook_guidelines.md; copy: a folder (default .)")
    p.add_argument("--overwrite", action="store_true", help="copy: replace files that already exist")

    a = ap.parse_args(argv)
    try:
        if a.cmd == "guide":
            from . import guidance
            if a.action == "list":
                print("\n".join(guidance.list_files()))
            elif a.action == "show":
                print(guidance.read(a.target or "AGENTS.md"))
            else:
                dest = a.target or "."
                written = {p.relative_to(dest).as_posix() for p in guidance.copy_to(dest, overwrite=a.overwrite)}
                kept = [n for n in guidance.list_files() if n not in written]
                print(f"Wrote {len(written)} guidance files to {dest}. "
                      "AI agents: read AGENTS.md first (Claude Code also reads CLAUDE.md).")
                if kept:
                    print(f"Kept {len(kept)} existing files (use --overwrite to replace them): {', '.join(kept)}")
                if {"AGENTS.md", "CLAUDE.md"} & set(kept):
                    print("If your AGENTS.md or CLAUDE.md is not ACER's, add a line telling your agent to run "
                          "`acer guide show AGENTS.md` and follow it.")
            return 0
        if a.cmd == "dag":
            dag = CausalDAG.from_json(a.path)
            dag.treatment = a.treatment or dag.treatment
            dag.outcome = a.outcome or dag.outcome
            if a.action == "validate":
                probs = dag.validate()
                print("\n".join(probs) or "DAG OK")
                return 1 if probs else 0
            if a.action == "export":
                print(dag.to_dagitty())
                return 0
            o = dag.optimal_adjustment_set()
            print(f"optimal: {sorted(o) if o is not None else 'n/a'}")
            print(f"minimal: {[sorted(s) for s in dag.minimal_adjustment_sets()]}")
            return 0

        cfg = load_config(a.config)
        ctx = RunContext(cfg)
        if a.cmd == "status":
            print(f"Run: {cfg.run_id} ({ctx.dir})")
            for k, v in STAGES.items():
                print(f"  {k} {v:28s} [{cfg.gate_type(k)}] {ctx.gate_status(k)}")
        elif a.cmd == "stage":
            run_stage(ctx, a.stage, force=a.force)
            s = f"{int(a.stage):02d}"
            print(f"Stage {s} done. Review {ctx.stage_dir(s)}/gate_request.md")
        elif a.cmd == "signoff":
            s = f"{int(a.stage):02d}"
            rec = ctx.signoff(s, a.by, a.decision, a.note, a.role)
            print(f"Recorded: {rec['stage']} {rec['decision']} by {rec['by']}")
        elif a.cmd == "run":
            if a.auto_approve_demo:
                print("WARNING: demo mode. All gates auto-approved as AUTO-DEMO. Synthetic data only.",
                      file=sys.stderr)
            run_all(ctx, a.auto_approve_demo, f"{int(a.start):02d}", f"{int(a.stop):02d}")
            print(f"Status written under {ctx.dir}")
    except GateError as e:
        print(f"GATE: {e}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
