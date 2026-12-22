"""Guidance for people and AI agents working with ACER, shipped inside the package.

The bundle mirrors the repository layout, so the paths inside the files still work once
copied into a project:

- `AGENTS.md`: the AI agent's operating rules (read first)
- `CLAUDE.md`: pointer for Claude Code
- `docs/causal_workflow.md`: how causal discovery and causal inference are structured
- `docs/reference.md`: commands, configuration, files and Python functions
- `docs/`: also the protocol overview, one file per stage, methods guides and the notebook guidelines
- `templates/`: fill-in templates (study config, variable dictionary, question, expert DAG,
  data-source card, DAG elicitation, analysis plan, decision log, gate sign-off)

From the command line use `acer guide list`, `acer guide show <file>` and
`acer guide copy [folder]`. In Python use :func:`list_files`, :func:`read` and :func:`copy_to`.
"""

from __future__ import annotations

from importlib import resources
from pathlib import Path

BUNDLE = "files"


def _root():
    return resources.files(__name__) / BUNDLE


def _walk(node, prefix=""):
    for child in sorted(node.iterdir(), key=lambda c: c.name):
        name = f"{prefix}{child.name}"
        if child.is_dir():
            yield from _walk(child, name + "/")
        elif not child.name.startswith("."):
            yield name


def list_files() -> list[str]:
    """Every guidance file, as a path relative to the project root (e.g. `docs/background/methods_guide.md`)."""
    return list(_walk(_root()))


def read(name: str) -> str:
    """Return the text of one guidance file, e.g. `read("AGENTS.md")`."""
    if name not in list_files():
        raise FileNotFoundError(f"No guidance file {name!r}. Available: {', '.join(list_files())}")
    node = _root()
    for part in name.split("/"):
        node = node / part
    return node.read_text(encoding="utf-8")


def copy_to(dest=".", overwrite: bool = False) -> list[Path]:
    """Copy the guidance into `dest`, keeping the layout. Existing files are kept unless
    `overwrite` is True. Returns the files written."""
    dest = Path(dest)
    written = []
    for name in list_files():
        target = dest / name
        if target.exists() and not overwrite:
            continue
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(read(name), encoding="utf-8")
        written.append(target)
    return written
