"""The working state shown in the brief belongs to this project and this task: another project's
file never shows, a fresh session starts clean, a resumed one keeps it."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
SCRIPTS = REPO / "plugin" / "scripts"
sys.path.insert(0, str(SCRIPTS))
sys.path.insert(0, str(REPO / "servers" / "shared"))
from youk_hook_utils import load_active_task  # noqa: E402


def _write(root: Path, slug: str, task: str) -> Path:
    f = root / "state" / "sessions" / slug / "active_task.json"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps({"task": task}))
    return f


def test_another_projects_task_never_shows(tmp_path: Path) -> None:
    _write(tmp_path, "other", "editing other.py")
    assert load_active_task(tmp_path, "mine") == {}
    _write(tmp_path, "mine", "editing mine.py")
    assert load_active_task(tmp_path, "mine") == {"task": "editing mine.py"}
    (tmp_path / "state" / "active_task.json").write_text(json.dumps({"task": "legacy"}))
    assert load_active_task(tmp_path, "nothing-here") == {"task": "legacy"}  # flat file kept


@pytest.mark.parametrize(("source", "kept"), [("startup", False), ("clear", False),
                                               ("resume", True), ("compact", True)])
def test_session_start_clears_only_for_a_new_task(tmp_path: Path, source: str, kept: bool) -> None:
    proj = tmp_path / "proj"
    proj.mkdir()
    data = tmp_path / "data"
    env = {k: v for k, v in os.environ.items() if k != "YOUK_ROOT"}
    env.update(CLAUDE_PLUGIN_DATA=str(data), CLAUDE_PLUGIN_ROOT=str(REPO))
    sys.path.insert(0, str(REPO / "servers" / "shared"))
    from project_identity import project_slug
    f = _write(data, project_slug(str(proj)), "editing a.py")
    payload = {"session_id": "s", "cwd": str(proj), "hook_event_name": "SessionStart", "source": source}
    done = subprocess.run([sys.executable, str(SCRIPTS / "session_start.py")], input=json.dumps(payload),
                          capture_output=True, text=True, env=env, timeout=60)
    assert done.returncode == 0, done.stderr
    assert f.exists() is kept
