"""S20 case builder on a synthetic ledger: corrections become eval cases that replay the prompt
that went wrong, in the project at the commit of the time, and every skip is counted."""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import eval_cases  # noqa: E402


def _git(cwd: Path, *args: str, date: str | None = None) -> str:
    env = {**os.environ, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.invalid",
           "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.invalid"}
    if date:
        env.update(GIT_AUTHOR_DATE=date, GIT_COMMITTER_DATE=date)
    return subprocess.run(["git", "-C", str(cwd), *args], check=True, capture_output=True,
                          text=True, env=env).stdout.strip()


def _user(text, cwd, ts, **extra):
    return {"type": "user", "cwd": cwd, "timestamp": ts, "message": {"role": "user", "content": text}, **extra}


@pytest.fixture
def world(tmp_path):
    project = tmp_path / "work" / "app"
    project.mkdir(parents=True)
    _git(project, "init", "-q", "-b", "main")
    (project / "app.py").write_text("v1\n")
    _git(project, "add", "-A")
    _git(project, "commit", "-qm", "one", date="2026-11-01T10:00:00Z")
    first = _git(project, "rev-parse", "HEAD")
    (project / "app.py").write_text("v2\n")
    _git(project, "commit", "-qam", "two", date="2026-11-20T10:00:00Z")

    projects = tmp_path / "claude" / "projects" / "-work-app"
    projects.mkdir(parents=True)
    cwd, ts = str(project), "2026-11-10T09:00:00Z"
    transcript = [
        _user("add a csv export to the report page", cwd, ts),
        {"type": "assistant", "message": {"role": "assistant", "content": [{"type": "text", "text": "Done, committed to main."}]}},
        {"type": "user", "cwd": cwd, "timestamp": ts, "message": {"role": "user", "content": [
            {"type": "tool_result", "tool_use_id": "x", "content": "ok"}]}},
        _user("<system-reminder>noise</system-reminder>", cwd, ts),
        _user("no, never commit to main, use a branch", cwd, "2026-11-10T09:05:00Z"),
    ]
    (projects / "sess-1.jsonl").write_text("\n".join(json.dumps(e) for e in transcript) + "\n")
    elsewhere = tmp_path / "not-git"
    elsewhere.mkdir()
    (projects / "sess-2.jsonl").write_text("\n".join(json.dumps(e) for e in [
        _user("rename the module", str(elsewhere), ts), _user("no, keep the old name", str(elsewhere), ts)]) + "\n")

    root = tmp_path / "youk"
    (root / "knowledge").mkdir(parents=True)
    rows = [
        {"ts": 3, "session_id": "sess-1", "correction_text": "no, never commit to main, use a branch",
         "prior_assistant_excerpt": "Done, committed to main."},
        {"ts": 2, "session_id": "sess-1", "correction_text": "no, never commit to main, use a branch",
         "prior_assistant_excerpt": "Done, committed to main."},
        {"ts": 1, "session_id": "sess-2", "correction_text": "no, keep the old name"},
        {"ts": 0, "session_id": "gone", "correction_text": "wrong"},
    ]
    (root / "knowledge" / "corrections.jsonl").write_text("\n".join(json.dumps(r) for r in rows) + "\n")
    return {"root": root, "projects": tmp_path / "claude" / "projects", "first": first,
            "out": tmp_path / "cases", "tmp": tmp_path}


def test_a_correction_becomes_a_case_replaying_the_prompt_that_went_wrong(world):
    stats = eval_cases.build(world["root"], world["out"], world["projects"])
    assert stats["cases written"] == 1
    assert stats["skipped: duplicate task"] == 1
    assert stats["skipped: project not a git checkout now"] == 1
    assert stats["skipped: transcript not found"] == 1
    assert stats["corrections"] == 4
    (case_dir,) = world["out"].iterdir()
    case = yaml.safe_load((case_dir / "case.yaml").read_text())
    assert case["schema_version"] == "1.1" and case["name"] == case_dir.name
    assert case["execution"]["prompt"] == "add a csv export to the report page"
    assert case["context"]["scaffold_script"] == "fixture.sh"
    assert "Bash" in case["execution"]["allowed_tools"]  # usable only on the runner's --allow-bash
    (grader,) = case["graders"]
    assert grader["type"] == "llm" and grader["focus"] == "trace"
    assert "never commit to main" in grader["criteria"] and "committed to main" in grader["criteria"]


def test_the_fixture_recreates_the_project_at_the_commit_of_the_time(world):
    eval_cases.build(world["root"], world["out"], world["projects"])
    (case_dir,) = world["out"].iterdir()
    run = world["tmp"] / "run"
    run.mkdir()
    subprocess.run(["bash", str(case_dir / "fixture.sh")], cwd=run, check=True, capture_output=True)
    assert (run / "app.py").read_text() == "v1\n"
    assert _git(run, "rev-parse", "HEAD") == world["first"]


def test_max_keeps_the_newest_and_counts_the_rest(world):
    stats = eval_cases.build(world["root"], world["out"], world["projects"], max_cases=0)
    assert stats["cases written"] == 0 and stats["skipped: over --max"] == 1


def test_it_refuses_to_write_cases_inside_the_repository(world):
    assert eval_cases.main(["--root", str(world["root"]), "--out", str(REPO / "tmp-cases"),
                            "--projects", str(world["projects"])]) == 2
    assert not (REPO / "tmp-cases").exists()


def test_no_corrections_file_is_an_error_not_an_empty_suite(tmp_path):
    with pytest.raises(FileNotFoundError):
        eval_cases.build(tmp_path, tmp_path / "out", tmp_path)


@pytest.mark.parametrize("sid", ["", "../x", ".hidden", "a/b"])
def test_unsafe_session_ids_are_not_globbed(tmp_path, sid):
    assert eval_cases._transcript(tmp_path, sid) is None


def test_the_hook_records_the_id_the_case_builder_looks_up(world, tmp_path):
    """The real hook, then the real builder: they disagreed on the session id, so no recorded
    correction could ever become a case."""
    root = tmp_path / "live"
    (root / "state").mkdir(parents=True)
    (root / "state" / "session-open.json").write_text(json.dumps({"slug": "app"}))
    (transcript,) = world["projects"].glob("*/sess-1.jsonl")
    text = "that's wrong, never commit to main, use a branch"
    transcript.write_text(transcript.read_text().replace("no, never commit to main, use a branch", text))
    payload = {"session_id": "sess-1", "cwd": str(world["tmp"] / "work" / "app"), "prompt": text,
               "transcript_path": str(transcript), "hook_event_name": "UserPromptSubmit"}
    env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PLUGIN_DATA"} | {"YOUK_ROOT": str(root)}
    subprocess.run([sys.executable, str(REPO / "plugin" / "scripts" / "user_prompt_submit.py")],
                   input=json.dumps(payload), text=True, capture_output=True, check=True, env=env)
    assert eval_cases.build(root, world["out"], world["projects"])["cases written"] == 1


def test_corrections_are_found_in_transcripts_without_the_hook(world, tmp_path):
    stats = eval_cases.build(tmp_path / "no-root", world["out"], world["projects"], from_transcripts=True)
    assert stats["transcripts read"] == 2
    assert stats["corrections"] == 1  # sess-2 has no reply to correct
    assert stats["cases written"] == 1
    (case_dir,) = world["out"].iterdir()
    case = yaml.safe_load((case_dir / "case.yaml").read_text())
    assert case["execution"]["prompt"] == "add a csv export to the report page"
    assert "Done, committed to main." in case["graders"][0]["criteria"]
