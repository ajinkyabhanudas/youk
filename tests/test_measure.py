"""measure scores hunt against the team's own later fixes, keeps youk-prompted fixes out of the
recall oracle, and never touches the proof gate."""
import importlib.util
import json
import pathlib
import subprocess

import pytest

_ROOT = pathlib.Path(__file__).parents[1]
spec = importlib.util.spec_from_file_location("measure", _ROOT / "next/hunt/measure.py")
measure = importlib.util.module_from_spec(spec)
spec.loader.exec_module(measure)


def git(repo, *args):
    env = {"GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@t", "GIT_COMMITTER_NAME": "t",
           "GIT_COMMITTER_EMAIL": "t@t", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_SYSTEM": "/dev/null"}
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True, env={"PATH": "/usr/bin:/bin", **env}).stdout.strip()


def commit(repo, title, **files):
    for name, body in files.items():
        (repo / name).write_text(body)
    git(repo, "add", "-A")
    git(repo, "commit", "-q", "-m", title)
    return git(repo, "rev-parse", "HEAD")


@pytest.fixture
def world(tmp_path):
    """A repo where, after the cutoff, the team fixes three things: one hunt flagged, one in a file
    hunt started from but missed, one in a file hunt never looked at (and a security escalation)."""
    repo = tmp_path / "repo"
    repo.mkdir()
    git(repo, "init", "-q")
    base = commit(repo, "init", **{
        "pay.py": "def total():\n    return 1\n", "cart.py": "def cart():\n    return 0\n",
        "search.py": "def search(q):\n    return q\n", "app.py": "def app():\n    return 1\n"})
    f1 = commit(repo, "fix: wrong total in checkout", **{"pay.py": "def total():\n    return 2\n"})
    commit(repo, "fix: crash on empty cart", **{"cart.py": "def cart():\n    return []\n"})
    commit(repo, "[security] fix: xss in search results", **{"search.py": "def search(q):\n    return escape(q)\n"})

    box = tmp_path / "hunt"
    box.mkdir()
    book = {
        "repo": str(repo), "ref": "HEAD", "tests": "x {files}", "at": "tests",
        "starts": [{"id": "001", "base": base, "why": "x", "files": ["pay.py", "cart.py"], "day": "2020-01-01", "state": "taken"}],
        "found": [
            {"id": "aa", "start": "001", "base": base, "day": "2020-01-01", "path": "pay.py", "line": 2, "say": "wrong total", "test": "test_pay.py",
             "gone": {"commit": f1, "day": "2020-02-01", "title": "fix: wrong total in checkout"}},
            {"id": "bb", "start": "001", "base": base, "day": "2020-01-01", "path": "app.py", "line": 2, "say": "an open fault", "test": "test_app.py"},
            {"id": "cc", "start": "001", "base": base, "day": "2020-01-01", "path": "app.py", "line": 5, "say": "a stale one", "test": "test_stale.py", "stale": True},
        ],
    }
    (box / "book.json").write_text(json.dumps(book))
    (box / "bar.json").write_text(json.dumps({"repo": str(repo), "before": "2020-01-15", "min_esc": 3, "escalated": ["money"], "profile": {}, "floor": ["security", "money"], "domain": "commerce"}))
    return box, repo


def run_score(box):
    measure.main(["score", "--dir", str(box), "--ref", "HEAD", "--min-signal", "1"])
    return json.loads((box / "measure.json").read_text())


def test_confirmed_by_the_teams_own_fix_is_counted(world):
    box, _ = world
    r = run_score(box)
    assert [c["id"] for c in r["confirmed_by_team_fix"]] == ["aa"]
    assert r["surfaced"] == 3


def test_recall_splits_covered_from_missed_and_attributes_each_miss(world):
    box, _ = world
    r = run_score(box)
    assert r["independent_hits"] == 1             # the pay fix hunt flagged, not raised, so independent
    assert len(r["missed"]) == 2                  # cart and search
    assert r["recall_proxy"] == round(1 / 3, 3)
    assert r["missed_depth"] == 1                 # cart.py: started from, nothing found
    assert r["missed_breadth"] == 1               # search.py: never started near


def test_without_raised_dates_the_oracle_is_marked_uncleaned(world):
    box, _ = world
    r = run_score(box)
    assert r["oracle"].startswith("uncleaned")
    assert r["youk_prompted"] == []


def test_raise_then_score_keeps_youk_prompted_fixes_out_of_recall(world):
    box, _ = world
    measure.main(["raise", "--dir", str(box), "--id", "aa", "--day", "2020-01-10"])  # surfaced before the team's fix
    r = run_score(box)
    assert r["oracle"] == "clean"
    assert [p["finding"] for p in r["youk_prompted"]] == ["aa"]   # reported as influence
    assert r["independent_hits"] == 0                            # and removed from the recall numerator
    assert r["recall_proxy"] == 0.0                              # 0 of 2 the team fixed on its own
    assert next(c for c in r["confirmed_by_team_fix"] if c["id"] == "aa")["prompted"] is True


def test_raise_records_the_fact_in_the_book(world):
    box, _ = world
    measure.main(["raise", "--dir", str(box), "--id", "aa", "--day", "2020-01-10"])
    book = json.loads((box / "book.json").read_text())
    assert next(f for f in book["found"] if f["id"] == "aa")["raised"] == "2020-01-10"


def test_raise_rejects_an_unknown_finding(world):
    box, _ = world
    with pytest.raises(SystemExit):
        measure.main(["raise", "--dir", str(box), "--id", "zz"])


def test_it_proposes_bounded_changes_and_never_touches_the_proof_gate(world):
    box, _ = world
    r = run_score(box)
    mechanisms = {p["mechanism"] for p in r["proposals"]}
    assert {"finder-coverage", "finder-strategy", "bar", "proof-robustness"} <= mechanisms
    assert all(p["touches_proof_gate"] is False for p in r["proposals"])
    assert r["proof_gate"].startswith("frozen")
    rob = next(p for p in r["proposals"] if p["mechanism"] == "proof-robustness")
    assert rob["apply"] == "human-only"


def test_the_future_reveals_a_calibration_gap_in_the_bar(world):
    box, _ = world
    r = run_score(box)
    assert "security" in r["calibration_under"]


def test_score_only_reads_the_book_and_changes_nothing(world):
    box, _ = world
    before = (box / "book.json").read_text()
    run_score(box)
    assert (box / "book.json").read_text() == before
