"""Guards made from past mistakes: only code may let one in."""
import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

HOME = Path(__file__).resolve().parent.parent / "next" / "guards"
GOOD = '''
WHY = "A naive time is wrong on other machines. Pass the zone."
PATHS = ["*.py"]
NEEDS = ["now("]
import ast
def check(path, text, tree):
    for n in ast.walk(tree):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "now" and not n.args:
            yield n.lineno
'''


def commit(repo, day, title, files):
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    when = f"{day}T12:00:00Z"
    who = ["-c", "user.name=Dev", "-c", "user.email=dev@example.com", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), *who, "commit", "-qm", title], check=True, env=os.environ | {"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when})
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def world(tmp_path, monkeypatch):
    repo = tmp_path / "company"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    commit(repo, "2026-06-01", "feat: jobs", {"jobs.py": "a = now()\nb = clock.now()\n", "other.py": "x = 1\n"})
    fix = commit(repo, "2026-06-02", "fix: time zone in jobs", {"jobs.py": "a = now()\nb = clock.now(UTC)\n"})
    commit(repo, "2026-06-03", "feat: more", {"other.py": "x = 1\ny = 2\n"})
    monkeypatch.syspath_prepend(str(HOME))
    sys.modules.pop("guards", None)
    m = importlib.import_module("guards")
    cases = tmp_path / "cases"
    span = ["--since", "2026-05-01", "--until", "2026-06-30"]
    assert m.main(["mine", "--repo", str(repo), *span, "--out", str(cases)]) == 0
    folder = tmp_path / "guards"
    folder.mkdir()
    book = folder / "book.json"

    def admit(source, name="zone", *more):
        (folder / f"{name}.py").write_text(source)
        return m.main(["admit", "--repo", str(repo), "--book", str(book), *span, "--case", str(cases / f"{fix[:10]}.json"), *more, str(folder / f"{name}.py")])

    return type("World", (), {"m": m, "repo": repo, "fix": fix, "cases": cases, "folder": folder, "book": book, "span": span, "admit": staticmethod(admit)})


def test_only_small_fixes_are_learned_from(world):
    case, = world.cases.glob("*.json")
    assert case.stem == world.fix[:10] and "clock.now(UTC)" in json.loads(case.read_text())["patch"]


def test_a_guard_that_finds_the_mistake_gets_in_and_stops_the_next_one(world, capsys):
    assert world.admit(GOOD) == 0
    commit(world.repo, "2026-07-01", "feat: reports", {"reports.py": "t = clock.now()\n"})
    capsys.readouterr()
    assert world.m.main(["check", "--repo", str(world.repo), "--book", str(world.book), "HEAD~1"]) == 1
    out = capsys.readouterr().out
    assert "reports.py:1" in out and "Pass the zone" in out


def test_old_code_that_only_moves_is_not_held_against_a_change(world):
    world.admit(GOOD)
    commit(world.repo, "2026-07-01", "old debt", {"debt.py": "t = clock.now()\n"})
    commit(world.repo, "2026-07-02", "feat: a line above it", {"debt.py": "z = 1\n\nt = clock.now()\n"})
    assert world.m.main(["check", "--repo", str(world.repo), "--book", str(world.book), "HEAD~1"]) == 0


def test_code_that_moves_to_another_file_is_not_new(world, capsys):
    world.admit(GOOD)
    commit(world.repo, "2026-07-01", "old debt", {"debt.py": "t = clock.now()\n"})
    commit(world.repo, "2026-07-02", "chore: move it", {"debt.py": "", "views/debt.py": "t = clock.now()\n"})
    run = ["check", "--repo", str(world.repo), "--book", str(world.book)]
    assert world.m.main([*run, "HEAD~1"]) == 0
    commit(world.repo, "2026-07-03", "feat: twice as much", {"views/debt.py": "", "views/new.py": "t = clock.now()\n", "views/other.py": "t = clock.now()\n"})
    capsys.readouterr()
    assert world.m.main([*run, "HEAD~1"]) == 1
    assert "1 to look at" in capsys.readouterr().out


@pytest.mark.parametrize("body, says", [
    ("    return []", "does not find the mistake"),
    ("    return [2]", "as much after the fix"),
    ("    return [1 / 0]", "ZeroDivisionError"),
    ("    while True: pass", "two seconds"),
])
def test_a_guard_that_does_not_work_stays_out(world, capsys, body, says):
    source = GOOD.split("def check")[0].replace('"now("', '"now"') + f"def check(path, text, tree):\n{body}\n"
    if body.endswith("[2]"):
        source = source.replace("[2]", "[1]")
    assert world.admit(source) == 1
    assert says in capsys.readouterr().out and not world.book.exists()


def test_a_guard_that_cries_wolf_stays_out(world, capsys):
    for i in range(3):
        commit(world.repo, f"2026-06-1{i}", "feat: fine code", {f"n{i}.py": "t = game.now()\n"})
    assert world.admit(GOOD, "zone", "--most", "2") == 1
    assert "speaks up" in capsys.readouterr().out


@pytest.mark.parametrize("line, says", [("import os", "import os"), ("x = open('/etc/passwd')", "use open"), ("x = ().__class__", "use __class__"), ("from subprocess import run", "import subprocess")])
def test_a_guard_may_only_read_what_it_is_given(world, capsys, line, says):
    assert world.admit(line + GOOD) == 1
    assert says in capsys.readouterr().out


def test_a_guard_changed_after_admission_has_to_earn_it_again(world):
    world.admit(GOOD)
    (world.folder / "zone.py").write_text(GOOD + "\n# quieter\n")
    with pytest.raises(SystemExit, match="Run admit again"):
        world.m.main(["check", "--repo", str(world.repo), "--book", str(world.book), "HEAD~1"])
