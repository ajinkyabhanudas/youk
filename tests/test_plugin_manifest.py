"""The plugin manifest must load in Claude Code, or none of youk's hooks run.

On 2026-10-05 the battery found that Claude Code 2.1.198 rejected plugin.json (author was a
string, hooks pointed outside the plugin root), so no hook ever fired under --plugin-dir. These
checks encode the rules that validation applies, with no dependency on the claude CLI.
"""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

PLUGIN = Path(__file__).parent.parent / "plugin"
MANIFEST = PLUGIN / ".claude-plugin" / "plugin.json"


def _manifest() -> dict:
    return json.loads(MANIFEST.read_text())


def test_author_is_an_object_with_a_name():
    author = _manifest()["author"]
    assert isinstance(author, dict) and author.get("name")


def test_hook_paths_stay_inside_the_plugin_root():
    hooks = _manifest().get("hooks")
    for ref in ([hooks] if isinstance(hooks, str) else (hooks or [])):
        assert isinstance(ref, str) and ".." not in ref and ref.startswith("./")
        assert (PLUGIN / ref).is_file()


def test_the_default_hooks_file_exists_and_every_script_it_runs_exists():
    hooks_file = PLUGIN / "hooks" / "hooks.json"
    data = json.loads(hooks_file.read_text())["hooks"]
    assert data
    for entries in data.values():
        for entry in entries:
            for hook in entry["hooks"]:
                script = hook["command"].split("${CLAUDE_PLUGIN_ROOT}/")[1].split('"')[0]
                assert (PLUGIN / script).is_file(), script


@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not installed")
def test_the_real_validator_passes_in_strict_mode():
    # Strict mode fails on fields Claude Code ignores. On 2026-12-21 two such fields carried
    # an install note that was no longer true, and nothing else read them.
    result = subprocess.run(
        ["claude", "plugin", "validate", "--strict", str(PLUGIN)],
        capture_output=True, text=True, timeout=120,
    )
    assert result.returncode == 0, result.stdout + result.stderr


ROOT = PLUGIN.parent


def test_the_repo_root_hooks_are_the_plugin_hooks_with_the_root_path():
    # The repo root is the installable plugin (marketplace installs copy only the plugin folder,
    # and the hooks import servers/shared). Its hooks must stay the plugin/ hooks, with
    # ${CLAUDE_PLUGIN_ROOT} meaning the repo root instead of plugin/.
    expected = (PLUGIN / "hooks" / "hooks.json").read_text().replace(
        "${CLAUDE_PLUGIN_ROOT}/scripts/", "${CLAUDE_PLUGIN_ROOT}/plugin/scripts/")
    assert (ROOT / "hooks" / "hooks.json").read_text() == expected, (
        "hooks/hooks.json drifted from plugin/hooks/hooks.json; regenerate it with the path rewrite")


def _root_entry() -> dict:
    return json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())["plugins"][0]


def test_the_root_plugin_is_defined_by_its_marketplace_entry_alone():
    # With strict false the entry, not a plugin.json, says what loads. A root plugin.json that
    # also listed components would make Claude Code refuse to load the plugin.
    assert not (ROOT / ".claude-plugin" / "plugin.json").exists()
    entry, plugin = _root_entry(), json.loads((PLUGIN / ".claude-plugin" / "plugin.json").read_text())
    assert entry["strict"] is False and entry["source"] == "./"
    for key in ("name", "version", "author", "homepage", "repository", "license", "keywords"):
        assert entry[key] == plugin[key], key


def test_the_no_docker_plugin_ships_exactly_the_skills_that_need_no_server():
    # A skill that calls youk-core or youk-code tools breaks the moment it runs without them.
    sys.path.insert(0, str(ROOT / "scripts"))
    import lean_skills
    listed = [s.removeprefix("./skills/") for s in _root_entry()["skills"]]
    assert listed == lean_skills.server_free_skills(ROOT), (
        "regenerate with: python3 scripts/lean_skills.py --write")
    assert "skill-forge" not in listed and "build" not in listed  # known server users
    assert "simplify" in listed and "verify" in listed            # known standalone


def test_a_bare_mention_of_a_tool_is_not_a_call():
    sys.path.insert(0, str(ROOT / "scripts"))
    import lean_skills
    tools = {"nfr_check", "check_doc_graph"}
    assert not lean_skills.needs_servers("It does not run nfr_check.", tools)
    assert lean_skills.needs_servers("Run check_doc_graph() first.", tools)
    assert lean_skills.needs_servers("call youk-core.optimize_intent", tools)


@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not installed")
def test_the_repo_root_marketplace_passes_strict_validation():
    target = "."
    result = subprocess.run(["claude", "plugin", "validate", "--strict", target], cwd=ROOT,
                            capture_output=True, text=True, timeout=180)
    assert result.returncode == 0, result.stdout + result.stderr
