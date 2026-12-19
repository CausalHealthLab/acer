"""Map site-specific data to the harmonised variable dictionary."""

from __future__ import annotations

import numpy as np
import pandas as pd

# Unit conversions: (variable-agnostic) from -> to -> function
UNIT_CONVERSIONS = {
    ("mmol/mol", "%"): lambda x: x / 10.929 + 2.15,          # HbA1c IFCC -> NGSP
    ("%", "mmol/mol"): lambda x: (x - 2.15) * 10.929,
    ("mg/dL", "mmol/L"): lambda x: x / 18.0,                 # glucose
    ("mmol/L", "mg/dL"): lambda x: x * 18.0,
    ("mg/dL_creatinine", "umol/L"): lambda x: x * 88.42,
    ("umol/L", "mg/dL_creatinine"): lambda x: x / 88.42,
    ("lb", "kg"): lambda x: x * 0.45359237,
    ("in", "cm"): lambda x: x * 2.54,
    ("mg/dL_cholesterol", "mmol/L"): lambda x: x / 38.67,
}


def harmonise(df: pd.DataFrame, mapping: dict, dictionary: dict) -> tuple[pd.DataFrame, list[str]]:
    """Apply rename -> recode -> unit conversion; keep dictionary variables.

    Returns the harmonised frame and a list of log lines describing every change.
    """
    log: list[str] = []
    out = df.copy()
    rename = mapping.get("rename", {}) or {}
    if rename:
        out = out.rename(columns=rename)
        log.append(f"renamed: {rename}")
    for var, codes in (mapping.get("recode", {}) or {}).items():
        if var not in out:
            log.append(f"WARNING recode: column '{var}' not found")
            continue
        before = out[var].copy()
        out[var] = before.map(codes)
        unmapped = before.notna() & out[var].isna()
        log.append(f"recoded {var}: {codes}" + (f" ({int(unmapped.sum())} unmapped -> NA)" if unmapped.any() else ""))
    for var, spec in (mapping.get("units", {}) or {}).items():
        key = (spec["from"], spec["to"])
        if key not in UNIT_CONVERSIONS:
            raise ValueError(f"No unit conversion registered for {key}; add it to UNIT_CONVERSIONS")
        out[var] = UNIT_CONVERSIONS[key](pd.to_numeric(out[var], errors="coerce"))
        log.append(f"converted {var}: {spec['from']} -> {spec['to']}")
    if dictionary:
        missing = [v for v in dictionary if v not in out.columns]
        if missing:
            log.append(f"WARNING dictionary variables absent at this site: {missing}")
            for v in missing:
                out[v] = np.nan
        extra = [c for c in out.columns if c not in dictionary]
        if extra:
            log.append(f"dropped columns not in dictionary: {extra}")
        out = out[list(dictionary)]
        for v, spec in dictionary.items():
            if spec.get("type") in ("continuous", "binary", "count"):
                out[v] = pd.to_numeric(out[v], errors="coerce")
    return out, log
