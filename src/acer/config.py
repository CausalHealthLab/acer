"""Load and validate a study configuration (``project.yaml``)."""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml

DEFAULTS: dict[str, Any] = {
    "project": {"run_id": "run", "output_dir": "runs", "seed": 0},
    "question": {"estimand": "ATE", "scale": "risk_difference", "negative_control_outcomes": []},
    "qc": {"max_missing": 0.2, "max_smd_between_sites": 0.5},
    "governance": {"pooling": "row_level"},
    "cohort": {"inclusion": [], "missing": "complete_case", "min_events": 20,
               "imputation": {"m": 20, "iterations": 10, "site_effects": False}},
    "discovery": {
        "method": "fci_overlap", "variables": None, "alpha": 0.01, "max_cond_set": 3, "bootstrap": 20,
        "bootstrap_fraction": 0.8, "edge_freq_threshold": 0.6, "cross_checks": [],
        "cross_check_rows": 4000, "forbidden_edges": [], "required_edges": [],
    },
    "identification": {"adjustment": "optimal", "trim": 0.01},
    "estimation": {"primary": "aipw", "secondary": ["gcomp", "ipw"], "learner": "logistic",
                   "folds": 5, "pooling": "random_effects"},
    "sensitivity": {"placebo_reps": 20, "random_common_cause_reps": 10, "subset_reps": 20,
                    "subset_fraction": 0.8, "leave_one_site_out": True, "imputations": 5,
                    "dowhy_refuters": False},
    "privacy": {"min_cell_size": 10},
    "gates": {},
}


class ConfigError(ValueError):
    pass


def _merge(base: dict, over: dict) -> dict:
    out = dict(base)
    for k, v in (over or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _merge(out[k], v)
        else:
            out[k] = v
    return out


@dataclass
class Config:
    raw: dict
    path: Path
    variables: dict = field(default_factory=dict)

    # convenient accessors -------------------------------------------------
    def __getitem__(self, key):
        return self.raw[key]

    def get(self, key, default=None):
        return self.raw.get(key, default)

    @property
    def run_id(self) -> str:
        return str(self.raw["project"]["run_id"])

    @property
    def run_dir(self) -> Path:
        return Path(self.raw["project"]["output_dir"]) / self.run_id

    @property
    def treatment(self) -> str:
        return self.raw["question"]["treatment"]

    @property
    def outcome(self) -> str:
        return self.raw["question"]["outcome"]

    @property
    def site_ids(self) -> list[str]:
        return [s["id"] for s in self.raw["sites"]]

    def unavailable(self, site: str) -> list[str]:
        """Dictionary fields a site does not record (declared in ``sites[].unavailable``)."""
        spec = next(s for s in self.raw["sites"] if s["id"] == site)
        return list(spec.get("unavailable", []) or [])

    def available(self, site: str) -> list[str]:
        """Dictionary fields a site records."""
        un = set(self.unavailable(site))
        return [v for v in self.variables if v not in un]

    def gate_type(self, stage: str) -> str:
        return str(self.raw.get("gates", {}).get(stage, "human"))

    def hash(self) -> str:
        blob = json.dumps(self.raw, sort_keys=True, default=str).encode()
        return hashlib.sha256(blob).hexdigest()[:16]

    def vars_with(self, **criteria) -> list[str]:
        out = []
        for name, spec in self.variables.items():
            if all(spec.get(k) == v for k, v in criteria.items()):
                out.append(name)
        return out


def load_config(path: str | Path) -> Config:
    path = Path(path)
    if not path.exists():
        raise ConfigError(f"Config not found: {path}")
    raw = _merge(DEFAULTS, yaml.safe_load(path.read_text()) or {})
    for key in ("question", "sites"):
        if key not in raw:
            raise ConfigError(f"Config is missing required section '{key}'")
    for key in ("treatment", "outcome"):
        if not raw["question"].get(key):
            raise ConfigError(f"question.{key} must be set")
    if not raw["sites"]:
        raise ConfigError("At least one site is required")
    ids = [s.get("id") for s in raw["sites"]]
    if len(set(ids)) != len(ids) or None in ids:
        raise ConfigError("Every site needs a unique 'id'")
    variables = {}
    if raw.get("variables"):
        vpath = Path(raw["variables"])
        if not vpath.exists():
            raise ConfigError(f"Variable dictionary not found: {vpath}")
        variables = (yaml.safe_load(vpath.read_text()) or {}).get("variables", {})
    cfg = Config(raw=raw, path=path, variables=variables)
    for v in (cfg.treatment, cfg.outcome):
        if variables and v not in variables:
            raise ConfigError(f"'{v}' is not in the variable dictionary")
    for s in raw["sites"]:
        bad = [v for v in (s.get("unavailable") or []) if variables and v not in variables]
        if bad:
            raise ConfigError(f"{s['id']}: unavailable fields not in the dictionary: {bad}")
        if {cfg.treatment, cfg.outcome} & set(s.get("unavailable") or []):
            raise ConfigError(f"{s['id']}: every site must record the treatment and the outcome")
    return cfg
