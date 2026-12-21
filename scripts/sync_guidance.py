"""Copy the guidance files into the package so they ship on PyPI.

The repository copies are the originals: AGENTS.md, CLAUDE.md, docs/ and templates/.
This script mirrors them into src/acer/guidance/files/. Run it after editing any of them;
`--check` only reports differences (the test suite runs the check).

    python scripts/sync_guidance.py          # update the bundled copies
    python scripts/sync_guidance.py --check  # exit 1 if they differ
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ["AGENTS.md", "CLAUDE.md", "docs", "templates"]
DEST = ROOT / "src" / "acer" / "guidance" / "files"
TEXT_SUFFIXES = {".md", ".txt", ".yaml", ".yml", ".toml", ".json", ".csv"}  # images stay on GitHub


def source_files() -> dict[str, Path]:
    out = {}
    for s in SOURCES:
        p = ROOT / s
        files = [p] if p.is_file() else sorted(f for f in p.rglob("*") if f.is_file())
        for f in files:
            rel = f.relative_to(ROOT).as_posix()
            if f.suffix.lower() in TEXT_SUFFIXES and not any(part.startswith(".") for part in rel.split("/")):
                out[rel] = f
    return out


def differences() -> list[str]:
    src = source_files()
    bundled = {f.relative_to(DEST).as_posix(): f for f in DEST.rglob("*") if f.is_file()} if DEST.exists() else {}
    probs = [f"missing from bundle: {k}" for k in sorted(set(src) - set(bundled))]
    probs += [f"not in repository: {k}" for k in sorted(set(bundled) - set(src))]
    probs += [f"differs: {k}" for k in sorted(set(src) & set(bundled)) if src[k].read_bytes() != bundled[k].read_bytes()]
    return probs


def sync() -> int:
    if DEST.exists():
        shutil.rmtree(DEST)
    src = source_files()
    for rel, f in src.items():
        t = DEST / rel
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(f, t)
    return len(src)


if __name__ == "__main__":
    if "--check" in sys.argv:
        probs = differences()
        print("\n".join(probs) or "Guidance bundle is up to date.")
        sys.exit(1 if probs else 0)
    print(f"Copied {sync()} files to {DEST.relative_to(ROOT)}")
