"""S20 ablation arms: each is the no-Docker plugin missing exactly one component, and its hooks
really run from the arm folder (an arm that silently lost a file its hooks import would be a
different arm than its name says)."""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import eval_arms  # noqa: E402


@pytest.fixture(scope="module")
def arms(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("arms")
    for arm in eval_arms.ARMS:
        eval_arms.build(arm, out)
    return out


def _tree(root: Path) -> dict[str, str]:
    return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(root.rglob("*")) if p.is_file()}


def _diff(a: dict, b: dict) -> set[str]:
    return {k for k in a.keys() | b.keys() if a.get(k) != b.get(k)}


MANIFEST = ".claude-plugin/plugin.json"
CONTEXT = str(eval_arms.CONTEXT)


def test_each_arm_differs_from_lean_only_in_its_component(arms):
    lean = _tree(arms / "lean")
    expect = {
        "no-guard": {"hooks/hooks.json"},
        "no-prompt": {"hooks/hooks.json"},
        "no-context": {CONTEXT},
        "no-gate": {CONTEXT},
        "no-skills": {k for k in lean if k.startswith("skills/")},
    }
    for arm, files in expect.items():
        assert _diff(lean, _tree(arms / arm)) == files | {MANIFEST}, arm


def test_the_hook_arms_drop_exactly_one_event(arms):
    lean = set(json.loads((arms / "lean" / "hooks" / "hooks.json").read_text())["hooks"])
    for arm, event in (("no-guard", "PreToolUse"), ("no-prompt", "UserPromptSubmit")):
        assert set(json.loads((arms / arm / "hooks" / "hooks.json").read_text())["hooks"]) == lean - {event}


def test_lean_carries_the_plugin_skills(arms):
    entry = json.loads((REPO / ".claude-plugin" / "marketplace.json").read_text())["plugins"][0]
    assert sorted(p.name for p in (arms / "lean" / "skills").iterdir()) == sorted(
        s.removeprefix("./skills/") for s in entry["skills"])


def _session_start(arm_dir: Path, tmp_path: Path) -> str:
    env = {k: v for k, v in os.environ.items() if k not in ("YOUK_ROOT", "YOUK_ARM")}
    env.update(CLAUDE_PLUGIN_ROOT=str(arm_dir), CLAUDE_PLUGIN_DATA=str(tmp_path / "data"),
               HOME=str(tmp_path / "h"))
    r = subprocess.run([sys.executable, str(arm_dir / "plugin" / "scripts" / "session_start.py")],
                       input=json.dumps({"hook_event_name": "SessionStart", "source": "startup",
                                         "cwd": "/w/proj", "session_id": "s"}),
                       capture_output=True, text=True, env=env, timeout=60)
    assert r.returncode == 0, r.stderr
    return r.stdout.strip()


def test_session_start_injects_what_each_arm_says(arms, tmp_path):
    full = (REPO / CONTEXT).read_text().strip()
    assert _session_start(arms / "lean", tmp_path) == full
    assert _session_start(arms / "no-context", tmp_path) == ""
    gateless = _session_start(arms / "no-gate", tmp_path)
    assert "Name the assumption" not in gateless and gateless.startswith("youk is active.")
    assert "Never push to main" in gateless


def test_every_hook_in_an_arm_runs_from_the_arm_folder(arms, tmp_path):
    # Copies of the arm elsewhere, so nothing can be read from the repository by accident.
    arm = shutil.copytree(arms / "lean", tmp_path / "moved" / "lean")
    env = {k: v for k, v in os.environ.items() if k not in ("YOUK_ROOT", "YOUK_ARM")}
    env.update(CLAUDE_PLUGIN_ROOT=str(arm), CLAUDE_PLUGIN_DATA=str(tmp_path / "data"),
               HOME=str(tmp_path / "h"), YOUK_CORE_URL="http://127.0.0.1:1")
    hooks = json.loads((arm / "hooks" / "hooks.json").read_text())["hooks"]
    payload = {"cwd": "/w/proj", "session_id": "s", "prompt": "can you implement a new endpoint",
               "tool_name": "Bash", "tool_input": {"command": "git push --force origin x"},
               "tool_response": {}, "tool_use_id": "t", "source": "startup"}
    for event, groups in hooks.items():
        for group in groups:
            for hook in group["hooks"]:
                cmd = hook["command"].replace("${CLAUDE_PLUGIN_ROOT}", str(arm))
                r = subprocess.run(cmd, shell=True, input=json.dumps({**payload, "hook_event_name": event}),
                                   capture_output=True, text=True, env=env, timeout=60)
                assert r.returncode == 0, (event, r.stderr)
                assert "Traceback" not in r.stderr, (event, r.stderr)
                if event == "PreToolUse":
                    assert '"permissionDecision": "deny"' in r.stdout, r.stdout  # the guard is live
    assert list((tmp_path / "data" / "state" / "events").rglob("*.jsonl")), "the usage tap wrote nothing"


def test_it_refuses_to_build_inside_the_repository():
    assert eval_arms.main(["--out", str(REPO / "tmp-arms")]) == 2
    assert not (REPO / "tmp-arms").exists()


@pytest.mark.skipif(shutil.which("claude") is None, reason="claude CLI not installed")
def test_every_arm_passes_strict_validation(arms):
    for arm in eval_arms.ARMS:
        r = subprocess.run(["claude", "plugin", "validate", "--strict", str(arms / arm)],
                           capture_output=True, text=True, timeout=180)
        assert r.returncode == 0, (arm, r.stdout + r.stderr)
