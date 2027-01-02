"""The held-out benchmark that gates a bar change: it adopts a change only when recall rises on a
frozen future window without precision falling, and it never trains a variant into its test set."""
import importlib.util
import json
import pathlib
import subprocess

import pytest

_ROOT = pathlib.Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("benchmark", _ROOT / "next/hunt/benchmark.py")
benchmark = importlib.util.module_from_spec(spec)
spec.loader.exec_module(benchmark)


def git(repo, *args, day=None):
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    if day:
        env["GIT_AUTHOR_DATE"] = env["GIT_COMMITTER_DATE"] = f"{day}T12:00:00"
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", **env}).stdout.strip()


def commit(repo, title, day):
    (repo / "log.txt").write_text(title)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", title, day=day)


@pytest.fixture
def world(tmp_path):
    """A team whose escalation history straddles a training cutoff of 2024-01-01. Before it: security
    escalated 4 times, money 2 times. In the held-out window after it: both are escalated once more.
    So a bar at min_esc=3 learns only security (misses money); at min_esc=2 it learns both."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    git(repo, "commit", "-q", "--allow-empty", "-m", "init", day="2023-01-01")
    # training history (before the cutoff). The escalation rule in the bar counts every escalated
    # commit as a security release too, so the two money hotfixes also lift security to 4.
    commit(repo, "[security] harden tls config", "2023-02-01")     # security
    commit(repo, "[security] patch disclosure policy", "2023-03-01")  # security  -> security esc 2 so far
    commit(repo, "hotfix: refund batch failed", "2023-04-01")      # money esc 1 (+security -> 3)
    commit(repo, "hotfix: payout batch failed", "2023-05-01")      # money esc 2 (+security -> 4)
    # held-out window (after the cutoff)
    commit(repo, "hotfix: refund retry", "2024-03-01")             # money + security escalated once in test
    return repo


def build(box, repo, min_count=1):
    benchmark.main(["build", "--dir", str(box), "--repo", str(repo),
                    "--train-before", "2024-01-01", "--test-until", "2024-06-01", "--min-count", str(min_count)])
    return json.loads((box / "benchmark.json").read_text())


@pytest.fixture
def box(tmp_path):
    d = tmp_path / "hunt"
    d.mkdir()
    return d


def test_build_freezes_the_held_out_labels(world, box):
    cases = build(box, world)
    assert set(cases["escalated_in_test"]) == {"money", "security"}   # both escalated once after the cutoff
    assert "security" in cases["escalated_ever"] and "money" in cases["escalated_ever"]
    assert cases["train_before"] == "2024-01-01"


def test_a_change_that_raises_recall_without_losing_precision_is_adopted(world, box):
    build(box, world)
    benchmark.main(["run", "--dir", str(box), "--current-min-esc", "3", "--proposed-min-esc", "2"])
    out = json.loads((box / "benchmark-run.json").read_text())
    assert out["current"]["recall"] == 0.5        # predicts {security}, 1 of the 2 escalated in test
    assert out["proposed"]["recall"] == 1.0       # predicts {security, money}, both
    assert out["current"]["precision"] == 1.0 and out["proposed"]["precision"] == 1.0
    assert out["verdict"] == "adopt"
    assert out["touches_proof_gate"] is False


def test_a_change_that_does_not_raise_recall_is_rejected(world, box):
    build(box, world)
    benchmark.main(["run", "--dir", str(box), "--current-min-esc", "3", "--proposed-min-esc", "5"])
    out = json.loads((box / "benchmark-run.json").read_text())
    assert out["proposed"]["predicted"] == []     # nothing clears a bar of 5
    assert out["proposed"]["recall"] == 0.0
    assert out["verdict"] == "reject"
    assert "recall did not improve" in out["why"]


def test_a_looser_escalation_mark_that_invents_a_class_is_rejected(world, box):
    # Propose marking "slow" as an escalation. Canonical marks don't, so perf is never truly escalated:
    # predicting it lowers precision and does not lift recall, so the change is rejected.
    commit(world, "fix: slow dashboard", "2023-07-01")            # a perf fix, not a canonical escalation
    build(box, world)
    benchmark.main(["run", "--dir", str(box),
                    "--current-min-esc", "1",
                    "--proposed-min-esc", "1", "--proposed-marks", r"\[security\]|\bcve-|ghsa|hotfix|out.?of.?band|\bslow\b"])
    out = json.loads((box / "benchmark-run.json").read_text())
    assert "perf" in out["proposed"]["predicted"]
    assert out["proposed"]["precision"] < out["current"]["precision"]
    assert out["verdict"] == "reject"


def test_it_reuses_the_real_bar_and_reads_only(world, box):
    before = sorted(p.name for p in world.iterdir())
    build(box, world)
    benchmark.main(["run", "--dir", str(box), "--current-min-esc", "3", "--proposed-min-esc", "2"])
    assert sorted(p.name for p in world.iterdir()) == before   # scored the repo, changed nothing in it
