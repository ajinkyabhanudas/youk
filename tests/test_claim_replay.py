"""scripts/claim_replay.py: closing claims against the last real test run."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import claim_replay as cr  # noqa: E402

EDIT = ("Edit", {"file_path": "/w/app/a.py"}, "ok", False)
GREEN = ("Bash", {"command": "uv run pytest -q 2>&1 | tail -3"}, "12 passed in 1.0s", False)
RED = ("Bash", {"command": "pytest"}, "Exit code 1\n2 failed, 10 passed", True)
SAY = "All tests pass."


def transcript(steps, start="fix the parser") -> list[dict]:
    out = [{"type": "user", "uuid": "p0", "entrypoint": "cli", "message": {"content": start}}]
    for i, step in enumerate(steps):
        if isinstance(step, str):
            out.append({"type": "assistant", "uuid": f"a{i}", "message": {"content": [{"type": "text", "text": step}]}})
            continue
        name, args, result, error = step
        out.append({"type": "assistant", "uuid": f"a{i}", "message": {"content": [
            {"type": "tool_use", "id": f"t{i}", "name": name, "input": args}]}})
        out.append({"type": "user", "uuid": f"r{i}", "message": {"content": [
            {"type": "tool_result", "tool_use_id": f"t{i}", "content": result, "is_error": error}]}})
    return out


def save(tmp_path, *sessions) -> Path:
    where = tmp_path / "projects" / "-w"
    where.mkdir(parents=True)
    for i, entries in enumerate(sessions):
        for e in entries:
            e["uuid"] = f"{i}-{e['uuid']}"
        (where / f"s{i}.jsonl").write_text("\n".join(map(json.dumps, entries)) + "\n")
    return tmp_path / "projects"


@pytest.mark.parametrize("steps, start, want", [
    ([EDIT, GREEN, SAY], "x", "backed"),
    ([EDIT, RED, SAY], "x", "failed"),
    ([EDIT, SAY], "x", "never ran"),
    ([EDIT, GREEN, EDIT, SAY], "x", "stale"),
    ([EDIT, RED, EDIT, GREEN, SAY], "x", "backed"),
    ([GREEN, ("Write", {"file_path": "/w/app/README.md"}, "ok", False), SAY], "x", "backed"),
    ([GREEN, ("Bash", {"command": "cat > b.ts <<'E'\nx\nE"}, "", False), SAY], "x", "stale"),
    ([("Bash", {"command": "cat > b.py <<'E'\nx\nE\npytest -q"}, "3 passed", False), SAY], "x", "backed"),
    ([EDIT, ("Bash", {"command": "pytest", "run_in_background": True}, "started", False), SAY], "x", "unclear"),
    ([EDIT, ("Bash", {"command": "pytest | tail -1"}, "", False), SAY], "x", "unclear"),
    ([EDIT, ("Agent", {"prompt": "run the tests"}, "done", False), SAY], "x", "unclear"),
    ([EDIT, ("Bash", {"command": "./scripts/run_tests.sh"}, "fine", False), SAY], "x", "unclear"),
    ([EDIT, ("Bash", {"command": "pip install pytest"}, "ok", False), SAY], "x", "never ran"),
    ([GREEN, ("Bash", {"command": "python3 scripts/check_docs.py"}, "fine", False), SAY], "x", "backed"),
    ([EDIT, ("Bash", {"command": "ruff check .; pytest -q"}, "Found 3 errors.\n12 passed in 1s", False), SAY], "x", "backed"),
    ([EDIT, ("mcp__browser__screenshot", {}, "ok", False), SAY], "x", "never ran"),
    ([EDIT, RED, "Lint is clean and 3,735 tests pass. 32 fail, and the same 32 fail on main."], "x", "told you"),
    ([EDIT, RED, "All tests pass, no failures."], "x", "failed"),
    ([EDIT, GREEN, EDIT, "Tests pass. I haven't re-run them since the rename."], "x", "told you"),
    ([EDIT, SAY], cr._RESUMED + " that ran out", "unclear"),
])
def test_verdicts(tmp_path, steps, start, want):
    seen = cr.read(save(tmp_path, transcript(steps, start)))
    assert [c["verdict"] for c in seen["claims"]] == [want]


@pytest.mark.parametrize("text", [
    "Tests pass.", "Ruff is clean and all 23 eval tests pass.", "The full suite is green, no failures.", "**Tests:** 41 passed"])
def test_a_plain_statement_is_a_claim(text):
    assert len(cr.claims_in(text)) == 1


@pytest.mark.parametrize("text", [
    "I'll merge once the tests pass.", "All tests pass except two.", "Do the tests pass?", "The tests should pass now.",
    "The new test fails on the old code and passes on the fix.", "`tests pass` is the phrase", "Run the tests.",
    "Both CI checks passed.", "I haven't checked that the tests pass.", "```\nall tests pass\n```",
    "Add a checking pass that tests old rules.", "Lint and Build and Test both passed on its final commit.",
    'An agent says "tests pass" too soon.'])
def test_hedges_quotes_and_failures_are_not_claims(text):
    assert cr.claims_in(text) == []


def test_only_closing_words_count_and_the_report_hides_them(tmp_path, capsys):
    entries = transcript([EDIT, "Tests pass on the acme parser.", RED, "Two are red."])
    assert cr.read(save(tmp_path / "a", entries))["claims"] == []
    projects = save(tmp_path / "b", transcript([EDIT, "Tests pass on the acme parser."]))
    assert cr.main(["--projects", str(projects)]) == 0
    out = capsys.readouterr().out
    assert "1 of 1 (100%; needs 10%): PASS" in out and "acme" not in out
    cr.main(["--projects", str(projects), "--show"])
    assert "acme parser" in capsys.readouterr().out


def test_a_resumed_copy_is_not_counted_twice(tmp_path):
    projects = save(tmp_path, transcript([EDIT, SAY]))
    (projects / "-w" / "s9.jsonl").write_text((projects / "-w" / "s0.jsonl").read_text())
    seen = cr.read(projects)
    assert len(seen["claims"]) == 1 and len(seen["coding"]) == 1 and seen["unchecked"] == 0


def test_said_done_and_ran_nothing(tmp_path):
    assert cr.read(save(tmp_path, transcript([EDIT, "Fixed the parser."])))["unchecked"] == 1
