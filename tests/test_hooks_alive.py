"""scripts/hooks_alive.py: silent hooks are reported, with the broken link."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import events
import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import hooks_alive  # noqa: E402

TAP = f'"{sys.executable}" "{REPO}/plugin/scripts/usage_tap.py"'


@pytest.fixture
def machine(tmp_path):
    root, claude = tmp_path / "youk", tmp_path / "claude"
    root.mkdir()
    (claude / "projects" / "-w").mkdir(parents=True)

    def build(hook_ts: str, used_ts: str, command: str | None):
        assert events.emit(root, "proj", kind="tool", name="Bash", src="hook", session="s", ts=hook_ts)
        (claude / "projects" / "-w" / "a.jsonl").write_text(json.dumps(
            {"type": "user", "timestamp": used_ts, "entrypoint": "cli", "message": {"content": "my secret prompt"}}) + "\n")
        hooks = {"PostToolUse": [{"hooks": [{"type": "command", "command": command}]}]} if command else {}
        (claude / "settings.json").write_text(json.dumps({"hooks": hooks}))
        return ["--root", str(root), "--claude-dir", str(claude)]
    return build


def test_kept_up_and_working(machine, capsys):
    assert hooks_alive.main(machine("2026-12-20T10:00:00+00:00", "2026-12-20T12:00:00Z", TAP)) == 0
    out = capsys.readouterr().out
    assert "ALIVE" in out and "works: the event was recorded" in out and "cli 1" in out
    assert "secret" not in out


def test_silent_and_not_registered(machine, capsys):
    assert hooks_alive.main(machine("2026-10-20T10:00:00+00:00", "2026-12-20T12:00:00Z", None)) == 1
    out = capsys.readouterr().out
    assert "SILENT" in out and "registered for: nothing" in out


def test_registered_but_the_script_is_gone(machine, capsys):
    gone = TAP.replace("plugin/scripts", "moved/plugin/scripts")
    assert hooks_alive.main(machine("2026-10-20T10:00:00+00:00", "2026-12-20T12:00:00Z", gone)) == 1
    assert "recorded nothing (exit 2)" in capsys.readouterr().out
