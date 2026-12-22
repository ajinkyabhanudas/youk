"""S20 runner and report, end to end against a fake `claude` (nothing here is paid).

The fake answers `claude plugin eval <arm> ... --json OUT` with scripted pass/fail runs per arm
and case, in the result shape a real run wrote (schemaVersion 1; cases[].arms.with/without[] with
passed, costUsd, error, skippedPaidGraders, graders[].scored/explanation)."""
from __future__ import annotations

import json
import os
import stat
import sys
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "scripts"))
import eval_ablation as ab  # noqa: E402

FAKE = r'''#!/usr/bin/env python3
import json, os, sys
from pathlib import Path
a = sys.argv[1:]
with open(os.environ["FAKE_LOG"], "a") as log:
    log.write(json.dumps(a) + "\n")
plugin = Path(a[2]); out = Path(a[a.index("--json") + 1]); ablation = a[a.index("--ablation") + 1]
plan = json.loads(Path(os.environ["FAKE_PLAN"]).read_text())
def runs(arm, case):
    res = []
    for p in plan[arm][case]:
        r = {"passed": p == 1, "score": float(p == 1), "costUsd": 0.5, "judgeCostUsd": 0.01,
             "error": None, "skippedPaidGraders": False,
             "graders": [{"name": "g", "passed": p == 1, "scored": True, "explanation": "ok"}]}
        if p == "skipped":
            r.update(passed=False, skippedPaidGraders=True)
            r["graders"][0]["explanation"] = "skipped: cost ceiling"
        res.append(r)
    return res
cases = sorted(p.name for p in (plugin / "evals").iterdir())
doc = {"schemaVersion": 1, "costUsd": 0.0, "suite": {"ablation": ablation}, "cases": []}
for c in cases:
    arms = {"with": runs(plugin.name, c)}
    if ablation == "with-without":
        arms["without"] = runs("bare", c)
    doc["costUsd"] += 0.5 * sum(len(v) for v in arms.values())
    doc["cases"].append({"name": c, "arms": arms})
out.write_text(json.dumps(doc))
sys.exit(0)
'''

MIXED = [f"m{i}" for i in range(6)]
BARE = {**{c: [1, 0, 0] for c in MIXED}, "ceil": [1, 1, 1], "floor": [0, 0, 0]}
LEAN = {**{c: [1, 1, 0] for c in MIXED}, "ceil": [1, 1, 1], "floor": [0, 0, 0]}
PLAN = {
    "bare": BARE, "lean": LEAN,
    "no-guard": LEAN,                                   # no effect
    "no-skills": {c: [0, 0, 0] for c in LEAN},          # removing it hurts
    "no-context": {**LEAN, "m0": [1, 1, "skipped"]},     # an ungraded run must not count as a fail
    "no-gate": LEAN, "no-prompt": LEAN,
}


@pytest.fixture
def env(tmp_path, monkeypatch):
    bin_dir = tmp_path / "bin"
    bin_dir.mkdir()
    fake = bin_dir / "claude"
    fake.write_text(FAKE)
    fake.chmod(fake.stat().st_mode | stat.S_IEXEC)
    monkeypatch.setenv("PATH", f"{bin_dir}{os.pathsep}{os.environ['PATH']}")
    (tmp_path / "plan.json").write_text(json.dumps(PLAN))
    monkeypatch.setenv("FAKE_PLAN", str(tmp_path / "plan.json"))
    monkeypatch.setenv("FAKE_LOG", str(tmp_path / "calls.jsonl"))
    arms, cases = tmp_path / "arms", tmp_path / "cases"
    for arm in ("lean", *ab.ABLATED):
        (arms / arm).mkdir(parents=True)
    for case in LEAN:
        (cases / case).mkdir(parents=True)
        (cases / case / "case.yaml").write_text("{}")
    return {"arms": arms, "cases": cases, "out": tmp_path / "out", "log": tmp_path / "calls.jsonl"}


def _calls(env) -> list[list[str]]:
    return [json.loads(ln) for ln in env["log"].read_text().splitlines()] if env["log"].exists() else []


def _pilot(env, cap="10"):
    return ab.main(["pilot", "--arms", str(env["arms"]), "--cases", str(env["cases"]),
                    "--out", str(env["out"]), "--cap-usd", cap])


def test_paid_steps_refuse_without_a_cap(env):
    with pytest.raises(SystemExit, match="--cap-usd"):
        ab.main(["pilot", "--arms", str(env["arms"]), "--cases", str(env["cases"]), "--out", str(env["out"])])
    assert _calls(env) == []


def test_the_pilot_runs_lean_with_its_baseline_under_the_cap(env):
    assert _pilot(env) == 0
    (call,) = _calls(env)
    assert call[:3] == ["plugin", "eval", str(env["arms"] / "lean")]
    assert call[call.index("--ablation") + 1] == "with-without"
    assert call[call.index("--max-cost-usd") + 1] == "10"
    assert "--scaffold" in call and "--trust-plugin" in call and "--keep-temp" in call
    assert "--allow-tools" not in call  # Bash only on the operator's explicit grant


def test_bash_is_granted_only_when_asked_and_earlier_results_survive_restaging(env):
    (env["arms"] / "lean" / "evals" / "results").mkdir(parents=True)
    (env["arms"] / "lean" / "evals" / "results" / "report.html").write_text("earlier")
    assert ab.main(["pilot", "--arms", str(env["arms"]), "--cases", str(env["cases"]),
                    "--out", str(env["out"]), "--cap-usd", "10", "--allow-bash"]) == 0
    (call,) = _calls(env)
    assert call[call.index("--allow-tools") + 1] == "Bash"
    assert (env["arms"] / "lean" / "evals" / "results" / "report.html").read_text() == "earlier"


def test_only_cases_the_baseline_sometimes_passes_are_informative(env):
    _pilot(env)
    assert ab.informative(env["out"]) == MIXED


def test_the_design_check_blocks_a_run_that_cannot_see_the_target(env):
    _pilot(env)
    report = ab.check_report(env["out"], 0.15, 60)
    assert report["informative_tasks"] == 6 and not report["ok"]
    assert ab.main(["run", "--arms", str(env["arms"]), "--cases", str(env["cases"]),
                    "--out", str(env["out"]), "--cap-usd", "60"]) == 1
    assert len(_calls(env)) == 1  # only the pilot; nothing spent on the arms


def test_a_passing_check_runs_each_arm_on_the_informative_cases_and_reports(env, monkeypatch):
    _pilot(env)
    monkeypatch.setattr(ab, "check_report", lambda *a, **k: {"ok": True, "problems": []})
    assert ab.main(["run", "--arms", str(env["arms"]), "--cases", str(env["cases"]),
                    "--out", str(env["out"]), "--cap-usd", "50"]) == 0
    arm_calls = _calls(env)[1:]
    assert [Path(c[2]).name for c in arm_calls] == list(ab.ABLATED)
    for c in arm_calls:
        assert c[c.index("--ablation") + 1] == "none"
        assert c[c.index("--max-cost-usd") + 1] == "10"  # the cap split across the arms
    assert sorted(p.name for p in (env["arms"] / "no-guard" / "evals").iterdir()) == MIXED

    out = ab.table(env["out"], 0.15)
    rows = {ln.split(" | ")[0].lstrip("| "): ln for ln in out.splitlines() if ln.startswith("| ")}
    assert "keep: removing it hurts" in rows["skills"]
    assert "-0.67" in rows["skills"]
    assert "cut candidate" in rows["contract guard (PreToolUse)"]
    assert "+0.00" in rows["contract guard (PreToolUse)"]
    # m0's skipped run is left out (2/2 = 1.0 vs lean's 2/3: +0.33 on one of 6 cases = +0.06).
    # Counted as a fail it would read 2/3 and the change +0.00.
    assert "| +0.06 |" in rows["session context"]
    assert "-0.33" in rows["the whole plugin (bare vs lean)"]
    assert "Informative cases: 6 of 8." in out


def test_a_result_that_is_not_an_eval_result_is_refused(env):
    env["out"].mkdir()
    (env["out"] / "lean.json").write_text(json.dumps({"hello": 1}))
    with pytest.raises(ValueError, match="not a claude plugin eval result"):
        ab.informative(env["out"])
