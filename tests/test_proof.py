"""proof.py must blame the right change, never leak what came later, and never call an unread change clean."""
import importlib.util
import json
import pathlib
import subprocess
import sys

import pytest

spec = importlib.util.spec_from_file_location("proof", pathlib.Path(__file__).parents[1] / "next/proof/proof.py")
proof = importlib.util.module_from_spec(spec)
spec.loader.exec_module(proof)

START = "def total(items):\n    return sum(items)\n"
SHARE = "def share(part, whole):\n    ratio = part / whole\n    return round(ratio * 100)\n"
SHARE_TEST = "import unittest\nfrom stats import share\n\nclass T(unittest.TestCase):\n    def test_nothing(self):\n        self.assertEqual(share(0, 0), 0)\n"


def commit(repo, day, title, files):
    for name, text in files.items():
        f = repo / name
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(text)
    when = f"{day}T12:00:00Z"
    env = {"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when, "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.org", "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.org", "PATH": "/usr/bin:/bin"}
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", title], check=True, env=env)
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def world(tmp_path):
    repo = tmp_path / "repo"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    commit(repo, "2026-01-01", "start", {"stats.py": START})
    bad = commit(repo, "2026-01-02", "feat: share", {"stats.py": START + "\n\n" + SHARE})
    calm = commit(repo, "2026-01-03", "feat: names", {"names.py": "def full(a, b):\n    return a + ' ' + b\n"})
    fix = commit(repo, "2026-01-05", "fix: share of nothing", {"stats.py": START + "\n\n" + SHARE.replace("part / whole", "part / whole if whole else 0"), "test_stats.py": SHARE_TEST})
    box = tmp_path / "box"

    def go(*args):
        return proof.main(["--dir", str(box), *map(str, args)])
    go("find", "--repo", repo, "--since", "2026-01-01", "--until", "2026-02-01", "--min-lines", 1)
    return type("W", (), {"go": staticmethod(go), "box": box, "bad": bad, "calm": calm, "fix": fix, "tmp": tmp_path, "repo": repo})


def read(f):
    return json.loads(pathlib.Path(f).read_text())


def confirmed(world):
    (world.tmp / "a.json").write_text(json.dumps([{"id": world.bad[:10], "yes": True, "bug": "crashes when the whole is 0"}]))
    world.go("confirm", "--answers", world.tmp / "a.json")


def test_it_blames_the_change_that_wrote_the_fault(world):
    cases = read(world.box / "cases.json")["cases"]
    bug, = [c for c in cases if c["kind"] == "bug"]
    assert (bug["change"], bug["fix"], bug["days"]) == (world.bad, world.fix, 3)
    assert bug["faults"] == [["stats.py", 6]]
    assert world.calm in [c["change"] for c in cases if c["kind"] == "quiet"]
    assert world.bad not in [c["change"] for c in cases if c["kind"] == "quiet"]


def test_a_bug_can_be_proven_by_running(world):
    world.go("confirm", "--tests", f"{sys.executable} -m unittest -q {{modules}}")
    assert read(world.box / "confirmed.json")[world.bad[:10]]["yes"] is True


def test_the_fix_is_no_bug_when_its_test_passed_all_along(world):
    commit(world.repo, "2026-01-06", "feat: more", {"more.py": "def two():\n    x = 2\n    return x\n"})
    commit(world.repo, "2026-01-07", "fix: more", {"more.py": "def two():\n    x = 1 + 1\n    return x\n", "test_more.py": "import unittest\nfrom more import two\n\nclass T(unittest.TestCase):\n    def test_two(self):\n        self.assertEqual(two(), 2)\n"})
    world.go("find", "--repo", world.repo, "--since", "2026-01-01", "--until", "2026-02-01", "--min-lines", 1)
    world.go("confirm", "--tests", f"{sys.executable} -m unittest -q {{modules}}")
    assert sorted(v["yes"] for v in read(world.box / "confirmed.json").values()) == [False, True]


def test_moving_old_code_is_not_letting_a_bug_in(world, capsys):
    old = "def rate(part, whole):\n    first = part * 100\n    second = first / whole\n    return round(second)\n"
    commit(world.repo, "2025-12-30", "feat: rate", {"old.py": old + "\n\ndef keep():\n    return 1\n"})
    commit(world.repo, "2026-01-08", "chore: move rate", {"old.py": "def keep():\n    return 1\n", "deep/new.py": "class Rate:\n" + "".join(f"    {row}\n" for row in old.splitlines())})
    commit(world.repo, "2026-01-09", "fix: rate of nothing", {"deep/new.py": "class Rate:\n" + "".join(f"    {row}\n" for row in old.replace("first / whole", "first / whole if whole else 0").splitlines())})
    world.go("find", "--repo", world.repo, "--since", "2026-01-01", "--until", "2026-02-01", "--min-lines", 1)
    assert "chore: move rate" not in [c["title"] for c in read(world.box / "cases.json")["cases"] if c["kind"] == "bug"]


def test_a_check_sees_only_the_past_and_only_new_remarks_count(world, capsys):
    confirmed(world)
    tool = world.tmp / "tool.py"
    tool.write_text("import os, pathlib, sys\nroot = pathlib.Path(sys.argv[1])\nassert not (root / '.git').exists()\n"
                    "for f in sorted(root.rglob('*.py')):\n    for n, l in enumerate(f.read_text().split('\\n'), 1):\n"
                    "        assert 'if whole' not in l\n        if 'return' in l or '/' in l: print(f'{f}:{n}:1: look at this')\n")
    world.go("check", "--name", "tool", "--run", f"{sys.executable} {tool} {{new}}")
    said = read(world.box / "runs/tool.json")["said"][world.bad[:10]]
    assert [(r["path"], r["line"]) for r in said] == [("stats.py", 6), ("stats.py", 7)]   # line 2 was there before


def test_the_whole_way_to_the_report(world, capsys):
    confirmed(world)
    said = {c["id"]: [] for c in read(world.box / "cases.json")["cases"]}
    (world.tmp / "blind.json").write_text(json.dumps(said))
    said[world.bad[:10]] = [{"path": "stats.py", "line": 6, "say": "fails when whole is 0"}, {"path": "stats.py", "line": 7, "say": "rounding"}]
    (world.tmp / "sharp.json").write_text(json.dumps(said))
    world.go("check", "--name", "sharp", "--said", world.tmp / "sharp.json")
    world.go("check", "--name", "blind", "--said", world.tmp / "blind.json")
    with pytest.raises(SystemExit, match="not judged yet"):
        world.go("report")
    world.go("match", world.tmp / "q.json")
    q = read(world.tmp / "q.json")
    assert len(q) == 2 and "sharp" not in json.dumps(q)          # the judge can't see whose remark it is
    (world.tmp / "m.json").write_text(json.dumps([{"id": x["id"], "yes": "fails when" in x["text"]} for x in q]))
    world.go("match", "--answers", world.tmp / "m.json")
    assert world.go("report", "--at-least", 50, "--page", world.tmp / "p.html") == 0
    r = read(world.box / "report.json")
    assert r["checks"]["sharp"]["caught"] == [world.bad[:10]] and r["checks"]["blind"]["caught"] == [] and r["missed"] == []
    assert "0 of 1 bugs would get through again" in (world.tmp / "p.html").read_text()
    (world.box / "runs/sharp.json").unlink()
    assert world.go("report", "--at-least", 50) == 1             # the gate falls when the check is gone


def test_it_says_what_a_check_lost_since_last_time(world, capsys):
    confirmed(world)
    said = {c["id"]: [] for c in read(world.box / "cases.json")["cases"]}
    (world.tmp / "after.json").write_text(json.dumps(said))
    said[world.bad[:10]] = [{"path": "stats.py", "line": 6, "say": "fails when whole is 0"}]
    (world.tmp / "before.json").write_text(json.dumps(said))
    world.go("check", "--name", "model", "--said", world.tmp / "before.json")
    world.go("check", "--name", "model-2", "--said", world.tmp / "after.json")
    world.go("match", world.tmp / "q.json")
    (world.tmp / "m.json").write_text(json.dumps([{"id": x["id"], "yes": True} for x in read(world.tmp / "q.json")]))
    world.go("match", "--answers", world.tmp / "m.json")
    world.go("check", "--name", "model", "--said", world.tmp / "after.json")
    world.go("report")
    drift = read(world.box / "report.json")["drift"]
    assert drift["model"]["lost"] == [world.bad[:10]] and drift["model"]["won"] == [] and drift["model"]["chance"] == 1
    assert "model-2" not in drift and "could be chance" in capsys.readouterr().out


def test_a_claim_with_a_test_is_believed_only_when_it_fails(world, capsys):
    confirmed(world)
    body = "import unittest\nfrom stats import share\n\nclass T(unittest.TestCase):\n    def test_it(self):\n        self.assertEqual({}, {})\n"
    for c in read(world.box / "cases.json")["cases"]:
        (world.tmp / "proofs" / c["id"]).mkdir(parents=True)
    at = world.tmp / "proofs" / world.bad[:10]
    (at / "test_a.py").write_text("# stats.py:6: a whole of 0 crashes\n" + body.format("share(0, 0)", 0))
    (at / "test_b.py").write_text("# stats.py:6: halves are wrong\n" + body.format("share(1, 2)", 50))
    (at / "test_c.py").write_text("# stats.py:6: tens are wrong\n" + body.format("share(1, 10)", 11))
    run = ["check", "--name", "breaker", "--proofs", world.tmp / "proofs", "--at", ".", "--tests", f"{sys.executable} -m unittest {{files}}"]
    world.go(*run)
    said = {r["test"]: r for r in read(world.box / "runs/breaker.json")["said"][world.bad[:10]]}
    assert set(said) == {"test_a.py", "test_c.py"}                       # b passed, so it is dropped
    assert said["test_a.py"]["repaired"] and not said["test_c.py"]["repaired"]
    assert "test_b.py: it passes" in capsys.readouterr().err               # and it says so
    (at / "test_d.py").write_text(body.format(1, 2))
    with pytest.raises(SystemExit, match="first line"):
        world.go(*run)


def test_silence_is_never_taken_for_a_clean_answer(world):
    confirmed(world)
    (world.tmp / "part.json").write_text("{}")
    with pytest.raises(SystemExit, match="no answer for"):
        world.go("check", "--name", "part", "--said", world.tmp / "part.json")
    with pytest.raises(SystemExit, match="nothing was recorded"):
        world.go("check", "--name", "broken", "--run", "exit 7")
    assert not (world.box / "runs/broken.json").exists()


def test_the_range_is_honest_about_few_cases():
    lo, hi = proof.between(7, 8)
    assert lo < 0.55 and hi > 0.97
    assert proof.between(0, 0) == (0.0, 1.0)
