"""The guidance shipped in the package matches the repository and can be listed, read and copied."""

import importlib.util
from pathlib import Path

from acer import guidance
from acer.cli import main

ROOT = Path(__file__).resolve().parents[1]


def _sync_module():
    spec = importlib.util.spec_from_file_location("sync_guidance", ROOT / "dev" / "sync_guidance.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_bundle_matches_repository():
    # Compare with the bundle of the acer package actually imported, so the test also
    # checks an installed wheel (the release workflow moves src/ aside).
    sync = _sync_module()
    sync.DEST = Path(guidance.__file__).resolve().parent / "files"
    assert sync.differences() == [], "run: python dev/sync_guidance.py"


def test_bundle_has_agent_rules_and_notebook_guidelines():
    names = guidance.list_files()
    for must in ["AGENTS.md", "CLAUDE.md", "docs/notebook_guidelines.md", "docs/background/methods_guide.md",
                 "docs/stages/3_inference/08_estimation.md", "templates/analysis_plan.md"]:
        assert must in names
    assert "docs/notebook_guidelines.md" in guidance.read("AGENTS.md")


def test_copy_and_cli(tmp_path, capsys):
    written = guidance.copy_to(tmp_path)
    assert (tmp_path / "AGENTS.md").exists() and len(written) == len(guidance.list_files())
    assert guidance.copy_to(tmp_path) == []  # existing files are kept
    assert main(["guide", "list"]) == 0
    assert "AGENTS.md" in capsys.readouterr().out
