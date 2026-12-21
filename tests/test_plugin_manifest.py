"""The plugin manifest must load in Claude Code, or none of youk's hooks run.

On 2026-10-05 the battery found that Claude Code 2.1.198 rejected plugin.json (author was a
string, hooks pointed outside the plugin root), so no hook ever fired under --plugin-dir. These
checks encode the rules that validation applies, with no dependency on the claude CLI.
"""
from __future__ import annotations

import json
import shutil
import subprocess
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


def test_the_root_manifest_matches_the_plugin_manifest_metadata():
    root, plugin = (json.loads((d / ".claude-plugin" / "plugin.json").read_text()) for d in (ROOT, PLUGIN))
    assert root == plugin


@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not installed")
@pytest.mark.parametrize("target", [".", ".claude-plugin/plugin.json"])
def test_the_repo_root_plugin_and_marketplace_pass_strict_validation(target):
    result = subprocess.run(["claude", "plugin", "validate", "--strict", target], cwd=ROOT,
                            capture_output=True, text=True, timeout=180)
    assert result.returncode == 0, result.stdout + result.stderr
