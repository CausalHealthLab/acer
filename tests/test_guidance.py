"""The guidance shipped in the package matches the repository and can be listed, read and copied."""

import importlib.util
import json
import posixpath
import re
from pathlib import Path

from acer import guidance
from acer.cli import main
from acer.config import DEFAULTS
from acer.graph import CausalDAG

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
    for must in ["AGENTS.md", "CLAUDE.md", "docs/causal_workflow.md", "docs/reference.md",
                 "templates/expert_dag.json", "docs/notebook_guidelines.md", "docs/background/methods_guide.md",
                 "docs/stages/3_inference/08_estimation.md", "templates/analysis_plan.md"]:
        assert must in names
    agents = guidance.read("AGENTS.md")
    for doc in ["docs/notebook_guidelines.md", "docs/causal_workflow.md", "docs/reference.md"]:
        assert doc in agents
    assert "docs/causal_workflow.md" in guidance.read("CLAUDE.md")


def test_links_between_bundled_documents_resolve():
    names = set(guidance.list_files())
    for name in [n for n in names if n.endswith(".md")]:
        for link in re.findall(r"\]\(([^)#\s]+)[^)]*\)", guidance.read(name)):
            if "://" not in link:
                target = posixpath.normpath(posixpath.join(posixpath.dirname(name), link))
                assert target in names, f"{name} links to {link}, which is not in the package"


def test_template_dag_is_valid():
    dag = CausalDAG.from_dict(json.loads(guidance.read("templates/expert_dag.json")))
    assert dag.validate() == []
    assert dag.minimal_adjustment_sets() == [{"age", "severity"}]


def test_reference_names_every_config_default():
    text = guidance.read("docs/reference.md")
    for section, keys in DEFAULTS.items():
        if section != "sensitivity":  # documented in the template
            for key in [k for k in keys if not isinstance(keys[k], dict)]:
                assert f"`{key}`" in text or f"`{section}.{key}`" in text or f".{key}`" in text, f"{section}.{key}"


def test_copy_and_cli(tmp_path, capsys):
    written = guidance.copy_to(tmp_path)
    assert (tmp_path / "AGENTS.md").exists() and len(written) == len(guidance.list_files())
    assert guidance.copy_to(tmp_path) == []  # existing files are kept
    assert main(["guide", "list"]) == 0
    assert "AGENTS.md" in capsys.readouterr().out


def test_copy_reports_files_it_kept(tmp_path, capsys):
    (tmp_path / "AGENTS.md").write_text("my own rules")
    assert main(["guide", "copy", str(tmp_path)]) == 0
    out = capsys.readouterr().out
    assert "Kept 1 existing files" in out and "acer guide show AGENTS.md" in out
    assert (tmp_path / "AGENTS.md").read_text() == "my own rules"
