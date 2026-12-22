"""Run context: stage folders, manifests, gate requests, sign-offs, decision log."""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
import subprocess
import uuid
from pathlib import Path
from typing import Any

import pandas as pd

from .config import Config

STAGES: dict[str, str] = {
    "01": "01_question_estimand",
    "02": "02_data_sources",
    "03": "03_harmonisation_quality",
    "04": "04_cohort",
    "05": "05_expert_dag",
    "06": "06_causal_discovery",
    "07": "07_identification",
    "08": "08_estimation",
    "09": "09_sensitivity",
    "10": "10_reporting",
}

DEMO_SIGNER = "AUTO-DEMO"

# Settings each stage reads, as (section,) or (section, key). A change to one of them puts that
# stage, and so every later stage, out of date. Settings read by several stages are listed at the first.
STAGE_CONFIG: dict[str, list[tuple[str, ...]]] = {
    "01": [("question",)],
    "02": [("sites",), ("governance",), ("privacy",)],
    "03": [("qc",)],  # plus the variable dictionary
    "04": [("cohort",), ("project", "seed")],
    "05": [("dag",), ("sap",)],
    "06": [("discovery",), ("sensitivity", "imputations")],
    "07": [("identification",), ("estimation", "learner")],
    "08": [("estimation",)],
    "09": [("sensitivity",)],
    "10": [("project", "name")],
}
# Files people write and may edit after a stage has run; their contents count as configuration.
STAGE_FILES: dict[str, list[tuple[str, ...]]] = {"01": [("question", "file")], "05": [("dag", "expert"), ("sap",)]}


def _now() -> str:
    return _dt.datetime.now(_dt.timezone.utc).isoformat(timespec="seconds")


def file_sha(path: Path) -> str | None:
    path = Path(path)
    if not path.is_file():
        return None
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:16]


def code_version() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"],
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return "uncommitted"


class GateError(RuntimeError):
    pass


class RunContext:
    def __init__(self, cfg: Config):
        self.cfg = cfg
        self.dir = cfg.run_dir
        self.dir.mkdir(parents=True, exist_ok=True)
        log = self.dir / "decision_log.md"
        if not log.exists():
            log.write_text(
                "# Decision log\n\n| # | Time (UTC) | Stage | Decision | Why | By |\n"
                "|---|---|---|---|---|---|\n")

    # folders ------------------------------------------------------------
    def stage_dir(self, stage: str) -> Path:
        d = self.dir / STAGES[stage]
        d.mkdir(parents=True, exist_ok=True)
        return d

    def path(self, stage: str, name: str) -> Path:
        p = self.stage_dir(stage) / name
        p.parent.mkdir(parents=True, exist_ok=True)
        return p

    # writing helpers ----------------------------------------------------
    def write_json(self, stage: str, name: str, obj: Any) -> Path:
        p = self.path(stage, name)
        p.write_text(json.dumps(obj, indent=2, default=_json_default))
        return p

    def read_json(self, stage: str, name: str) -> Any:
        return json.loads((self.stage_dir(stage) / name).read_text())

    def write_csv(self, stage: str, name: str, df: pd.DataFrame, index=False) -> Path:
        p = self.path(stage, name)
        df.to_csv(p, index=index)
        return p

    def write_text(self, stage: str, name: str, text: str) -> Path:
        p = self.path(stage, name)
        p.write_text(text)
        return p

    # decision log -------------------------------------------------------
    def log_decision(self, stage: str, decision: str, why: str, by: str = "agent") -> None:
        log = self.dir / "decision_log.md"
        n = sum(1 for line in log.read_text().splitlines() if line.startswith("| ") and
                line.split("|")[1].strip().isdigit()) + 1
        clean = lambda s: str(s).replace("|", "/").replace("\n", " ")
        with log.open("a") as f:
            f.write(f"| {n} | {_now()} | {stage} | {clean(decision)} | {clean(why)} | {clean(by)} |\n")

    # manifests ----------------------------------------------------------
    def write_manifest(self, stage: str, inputs: list[Path], started: str, extra: dict | None = None):
        d = self.stage_dir(stage)
        outputs = sorted(p for p in d.rglob("*") if p.is_file() and p.name not in
                         {"manifest.json", "signoff.json"})
        manifest = {
            "stage": STAGES[stage],
            "run_id": self.cfg.run_id,
            "execution_id": uuid.uuid4().hex,   # makes every run distinct, even with identical outputs
            "started": started,
            "finished": _now(),
            "config": str(self.cfg.path),
            "config_hash": self.cfg.hash(),
            "stage_config_hash": self.stage_config_hash(stage),
            "previous_manifest": self._manifest_sha(self._previous(stage)),
            "code_version": code_version(),
            "inputs": {str(p): file_sha(p) for p in inputs},
            "outputs": {str(p.relative_to(d)): file_sha(p) for p in outputs},
            **(extra or {}),
        }
        (d / "manifest.json").write_text(json.dumps(manifest, indent=2, default=_json_default))
        return manifest

    # is a stage's work still current? --------------------------------------
    @staticmethod
    def _previous(stage: str) -> str | None:
        prev = f"{int(stage) - 1:02d}"
        return prev if prev in STAGES else None

    def _manifest_sha(self, stage: str | None) -> str | None:
        return file_sha(self.dir / STAGES[stage] / "manifest.json") if stage else None

    def stage_config_hash(self, stage: str) -> str:
        """Hash of the settings, and the hand-written files they point to, that one stage uses."""
        def get(path):
            node = self.cfg.raw
            for key in path:
                node = node.get(key) if isinstance(node, dict) else None
            return node
        used = {".".join(p): get(p) for p in STAGE_CONFIG[stage]}
        for p in STAGE_FILES.get(stage, []):
            name = get(p)
            used["file:" + ".".join(p)] = file_sha(name) if name else None
        if stage == "03":
            used["dictionary"] = self.cfg.variables
        return hashlib.sha256(json.dumps(used, sort_keys=True, default=str).encode()).hexdigest()[:16]

    def out_of_date(self, stage: str) -> tuple[str, str] | None:
        """``(stage to rerun, reason)`` if this stage's outputs no longer match the config or an earlier
        stage, else None. Earlier stages are checked first, so the answer is where to restart."""
        d = self.dir / STAGES[stage]
        if not (d / "manifest.json").exists():
            return None
        prev = self._previous(stage)
        earlier = self.out_of_date(prev) if prev else None
        if earlier:
            return earlier
        m = json.loads((d / "manifest.json").read_text())
        if "stage_config_hash" not in m:
            return stage, f"stage {stage} was run by an older ACER, which did not record what an approval covers"
        if m["stage_config_hash"] != self.stage_config_hash(stage):
            return stage, f"the settings or files stage {stage} uses changed after it ran"
        if m["previous_manifest"] != self._manifest_sha(prev):
            return stage, f"stage {prev} was rerun after stage {stage}"
        return None

    # gates --------------------------------------------------------------
    def signoff_path(self, stage: str) -> Path:
        return self.dir / STAGES[stage] / "signoff.json"

    def signoff(self, stage: str, by: str, decision: str, note: str = "", role: str = "") -> dict:
        if decision not in {"approve", "revise", "stop"}:
            raise ValueError("decision must be approve, revise or stop")
        if not (self.dir / STAGES[stage] / "manifest.json").exists():
            raise GateError(f"Stage {stage} has not been run; nothing to sign off")
        stale = self.out_of_date(stage)
        if stale and decision == "approve":
            raise GateError(f"Stage {stage} cannot be approved: {stale[1]}. Rerun from stage {stale[0]} first")
        rec = {"stage": STAGES[stage], "by": by, "role": role, "decision": decision,
               "note": note, "time": _now(), "config_hash": self.cfg.hash(),
               "manifest": self._manifest_sha(stage)}   # the exact run this decision is about
        self.signoff_path(stage).write_text(json.dumps(rec, indent=2))
        self.log_decision(stage, f"Gate {stage}: {decision}", note or "-", by)
        return rec

    def gate_status(self, stage: str) -> str:
        d = self.dir / STAGES[stage]
        if not (d / "manifest.json").exists():
            return "not run"
        stale = self.out_of_date(stage)
        if stale:
            return f"out of date: {stale[1]}"
        if self.cfg.gate_type(stage) == "auto":
            m = json.loads((d / "manifest.json").read_text())
            return "approved (auto)" if m.get("auto_gate_passed") else "auto gate failed"
        sp = d / "signoff.json"
        if not sp.exists():
            return "awaiting sign-off"
        rec = json.loads(sp.read_text())
        if rec.get("manifest") != self._manifest_sha(stage):
            return f"awaiting sign-off (rerun since the last decision, {rec['decision']} by {rec['by']})"
        tag = " [DEMO]" if rec["by"] == DEMO_SIGNER else ""
        return f"{rec['decision']} by {rec['by']}{tag}"

    def is_approved(self, stage: str) -> bool:
        s = self.gate_status(stage)
        return s.startswith("approve")

    def require_previous(self, stage: str) -> None:
        prev = self._previous(stage)
        if prev and not self.is_approved(prev):
            stale = self.out_of_date(prev)
            if stale:
                raise GateError(f"Stage {stage} cannot run: {stale[1]}. Rerun from stage {stale[0]} "
                                f"(acer stage {stale[0]}), then have each stage signed off again")
            raise GateError(
                f"Stage {stage} needs gate {prev} approved first (status: {self.gate_status(prev)}). "
                f"Sign off with: acer signoff {prev} --by NAME --decision approve")

    def is_demo(self) -> bool:
        for s in STAGES:
            sp = self.signoff_path(s)
            if sp.exists() and json.loads(sp.read_text()).get("by") == DEMO_SIGNER:
                return True
        return False


def _json_default(o):
    import numpy as np
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.ndarray,)):
        return o.tolist()
    if isinstance(o, (set, frozenset)):
        return sorted(o)
    if isinstance(o, Path):
        return str(o)
    raise TypeError(f"not JSON serialisable: {type(o)}")
