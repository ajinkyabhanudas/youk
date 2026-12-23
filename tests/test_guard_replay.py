"""scripts/guard_replay.py: past commands through the real guard, judged by what happened next."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import guard_replay  # noqa: E402


@pytest.fixture
def projects(tmp_path, monkeypatch):
    monkeypatch.delenv("YOUK_GUARD_OFF", raising=False)
    where = tmp_path / "projects" / "-w"
    where.mkdir(parents=True)
    base = {"sessionId": "s1", "cwd": "/w/app", "entrypoint": "cli", "timestamp": "2026-12-01T10:00:00Z"}
    calls = [("a", "Bash", {"command": "git commit -m secretword"}, "main", False),
             ("b", "Bash", {"command": "git commit -m x"}, "feature", False),
             ("c", "Bash", {"command": "git push --force origin feature"}, "feature", True),
             ("d", "Bash", {"command": 'gh pr create --title ok --body "did it"'}, "feature", False),
             ("e", "Read", {"file_path": "/w/app/.env"}, "feature", False),
             ("f", "Bash", {"command": "git -C /w/other commit -m x"}, "main", False)]
    lines = [{**base, "type": "user", "uuid": "u1", "message": {"content": "do it"}}]
    for i, name, tool_input, branch, error in calls:
        lines.append({**base, "type": "assistant", "gitBranch": branch, "message": {"content": [
            {"type": "tool_use", "id": i, "name": name, "input": tool_input}]}})
        lines.append({**base, "type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": i, "content": "x", "is_error": error}]}})
    text = "\n".join(json.dumps(x) for x in lines) + "\n"
    (where / "s1.jsonl").write_text(text)
    (where / "resumed.jsonl").write_text(text)  # a resumed session repeats its history
    return tmp_path / "projects"


def test_each_command_is_judged_once_on_its_own_branch(projects):
    calls, seen = guard_replay.read_calls(projects)
    assert len(calls) == 6 and seen["prompts"] == 1 and list(seen["sessions"]) == ["s1"]
    assert {h["id"]: (h["rule"], h["went_through"]) for h in guard_replay.replay(calls)} == {
        "a": ("commit-on-default-branch", True), "c": ("force-push", False), "d": ("pr-structure", True)}
    assert [c["id"] for c in guard_replay.dotenv_reads(calls)] == ["e"]


def test_report_labels_and_bar(projects, tmp_path, monkeypatch, capsys):
    monkeypatch.setattr(guard_replay, "hook_ms", lambda: dict.fromkeys(guard_replay.SCRIPTS, 40.0))
    args = ["--projects", str(projects), "--labels", str(tmp_path / "labels.json")]
    assert guard_replay.main(args) == 0
    out = capsys.readouterr().out
    assert "1 of 1 not labelled yet" in out and "secretword" not in out
    monkeypatch.setattr("builtins.input", lambda _: "y")
    assert guard_replay.main([*args, "--label"]) == 0
    out = capsys.readouterr().out
    assert "right calls: 1 of 1 (needs 9 in 10): PASS" in out and "delay per shell command: 40 ms" in out
    assert json.loads((tmp_path / "labels.json").read_text()) == {"a": "right"}


def test_no_catch_is_a_fail_not_a_pass():
    assert sum("FAIL" in line for line in guard_replay.verdict(10, [], {}, 40)) == 2


def test_the_real_hooks_can_be_timed():
    assert all(t > 0 for t in guard_replay.hook_ms(runs=1).values())
