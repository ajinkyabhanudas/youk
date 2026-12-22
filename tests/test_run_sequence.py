"""E2 sequence runner on a real fixture repo: memory flows only in the on arm, the control gets
unrelated text as long as the on arm's brief, resuming keeps order, and the gates hold."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts" / "sim"))
import run_battery as rb  # noqa: E402
import run_sequence as rs  # noqa: E402

TOPICS = ["invoice", "ledger", "invoice", "ledger", "invoice", "ledger"]


def _git(cwd: Path, *args: str) -> str:
    return subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, check=True).stdout.strip()


@pytest.fixture()
def project(tmp_path: Path) -> dict:
    repo = tmp_path / "fixture"
    repo.mkdir()
    _git(repo, "init", "-q")
    _git(repo, "config", "user.email", "t@example.com")
    _git(repo, "config", "user.name", "t")
    (repo / "README").write_text("x\n")
    _git(repo, "add", ".")
    _git(repo, "commit", "-qm", "init")
    tasks = []
    for i, topic in enumerate(TOPICS):
        parent = _git(repo, "rev-parse", "HEAD")
        (repo / f"m{i}.py").write_text(f"def f{i}():\n    return {i}\n")
        (repo / f"test_m{i}.py").write_text(f"from m{i} import f{i}\n\ndef test_f():\n    assert f{i}() == {i}\n")
        _git(repo, "add", ".")
        _git(repo, "commit", "-qm", f"add {topic} {i}")
        tasks.append({"id": f"fx-{i}", "repo": "fixture", "sha": _git(repo, "rev-parse", "HEAD"),
                      "parent_sha": parent, "prompt": f"add the {topic} total helper f{i} in m{i}.py",
                      "test_cmd": "{python} -m pytest {tests} -q -p no:cacheprovider",
                      "hidden_tests": [f"test_m{i}.py"], "runnable_tests": [f"test_m{i}.py"],
                      "added_tests": [f"test_m{i}.py"], "source_files": [f"m{i}.py"]})
    return {"repo": repo, "tasks": tasks, "repos": {"fixture": {"name": "fixture", "path": str(repo)}}}


def _recording(log: list) -> rb.Agent:
    def agent(spec, workdir, ctx):
        root = ctx["youk_root"]
        f = root / "knowledge" / "projects" / ctx["slug"] / "contracts.md"
        log.append({"arm": spec.arm, "task": spec.task["id"], "brief": ctx["brief"],
                    "claude_md": ctx["claude_md"], "contracts": f.read_text() if f.exists() else ""})
        return rs.fake_agent(spec, workdir, ctx)
    return agent


def test_sequences_follow_commit_order_and_drop_a_short_tail(project) -> None:
    shuffled = list(reversed(project["tasks"])) + [{"id": "pub", "repo": "x", "public": True}]
    seqs, skipped = rs.build_sequences(shuffled, project["repos"], length=4)
    assert [t["id"] for t in seqs[0]["tasks"]] == ["fx-0", "fx-1", "fx-2", "fx-3"]
    assert len(seqs) == 1 and skipped == {"no local repo": 1, "tail shorter than a sequence": 2}
    gone = {"fixture": {"name": "fixture", "path": str(project["repo"]) + "-missing"}}
    assert rs.build_sequences(shuffled[:6], gone, length=4) == ([], {f"no checkout at {project['repo']}-missing": 6})


def test_memory_reaches_only_the_on_arm_and_control_matches_its_length(project, tmp_path) -> None:
    seqs, _ = rs.build_sequences(project["tasks"], project["repos"], length=6)
    log: list = []
    out = tmp_path / "e2.jsonl"
    result = rs.run(seqs, 1, project["repos"], tmp_path / "work", out, _recording(log), rs.fake_learner,
                    cap=None, max_run=1.0, check_hooks=False, log=lambda _: None)
    assert result["ran"] == 18 and not result["stopped"]
    rows = rs.load_rows(out)
    on = [e for e in log if e["arm"] == "on"]
    assert on[0]["contracts"] == "" and "invoice" in on[1]["contracts"]  # learned after task 1
    assert on[2]["brief"] and "invoice" in on[2]["brief"]                  # the real hook showed it
    assert all(e["contracts"] == "" and e["brief"] == "" for e in log if e["arm"] in ("off", "control"))
    for pos in range(6):
        on_row = next(r for r in rows if r["arm"] == "on" and r["pos"] == pos)
        ctl = next(e for e in log if e["arm"] == "control" and e["task"] == f"fx-{pos}")
        assert len(ctl["claude_md"]) == on_row["brief_chars"]
        assert "invoice" not in ctl["claude_md"] and "def " not in ctl["claude_md"]
    assert all(r["passed"] is not None for r in rows)  # graded by the restored hidden tests
    assert "forward transfer (on - off)" in rs.report(rows)


def test_resume_keeps_order_and_the_cap_stops_before_a_run(project, tmp_path) -> None:
    seqs, _ = rs.build_sequences(project["tasks"], project["repos"], length=6)
    out = tmp_path / "e2.jsonl"
    first = rs.run(seqs, 1, project["repos"], tmp_path / "work", out, rs.fake_agent, rs.fake_learner,
                   cap=0.5, max_run=0.2, check_hooks=False, log=lambda _: None)
    assert first["stopped"].startswith("stopped before") and first["ran"] == 1  # off fits; on needs 0.2 + 0.5 learn
    again = rs.run(seqs, 1, project["repos"], tmp_path / "work", out, rs.fake_agent, rs.fake_learner,
                   cap=None, max_run=0.2, check_hooks=False, log=lambda _: None)
    assert again["ran"] == 17
    keys = [(r["pos"], r["arm"]) for r in rs.load_rows(out)]
    assert len(set(keys)) == 18 and keys[:3] == [(0, "off"), (0, "on"), (0, "control")]


def test_learned_lines_are_capped_deduped_and_purpose_comes_from_learn() -> None:
    text = "\n".join(f"- rule {i}. Verified by: x" for i in range(9)) + "\nnot a line\nNONE"
    assert len(rs.parse_learned(text)) == rs.MAX_LEARNED and rs.parse_learned("NONE") == []
    assert "later session" in rs.memory_purpose()


def test_append_contracts_skips_repeats(tmp_path) -> None:
    assert rs.append_contracts(tmp_path, "p", ["- a", "- b"]) == 2
    assert rs.append_contracts(tmp_path, "p", ["- A", "- c"]) == 1


def test_a_real_run_needs_a_cap_and_a_pilot_that_can_see_the_effect(project, tmp_path, monkeypatch) -> None:
    tasks_dir = tmp_path / "tasks"
    tasks_dir.mkdir()
    for t in project["tasks"]:
        (tasks_dir / f"{t['id']}.yaml").write_text(json.dumps(t))
    repos = tmp_path / "repos.yaml"
    repos.write_text(json.dumps({"repos": [project["repos"]["fixture"]]}))
    base = ["run", "--tasks-dir", str(tasks_dir), "--repos", str(repos), "--length", "6",
            "--work-dir", str(tmp_path / "w"), "--out", str(tmp_path / "o.jsonl")]
    with pytest.raises(SystemExit):
        rs.main(base)                                        # no cap
    assert rs.main(base + ["--cap-usd", "5"]) == 2           # no pilot
    pilot = tmp_path / "pilot.jsonl"
    pilot.write_text("".join(json.dumps({"task": f"fx-{i}", "arm": "bare", "status": "ok", "passed": True,
                                         "cost_usd": 1.0}) + "\n" for i in range(6) for _ in range(2)))
    assert rs.main(base + ["--cap-usd", "5", "--pilot", str(pilot)]) == 2   # all ceiling tasks
    assert not (tmp_path / "o.jsonl").exists()               # nothing ran, nothing spent
    assert rs.main(["plan", "--tasks-dir", str(tasks_dir), "--repos", str(repos), "--length", "6"]) == 0
