"""hunt.py must believe no claim it has not seen fail, call no unfinished hunt clean, and name the commit that cured a fault."""
import importlib.util
import json
import pathlib
import subprocess
import sys

import pytest

spec = importlib.util.spec_from_file_location("hunt", pathlib.Path(__file__).parents[1] / "next/hunt/hunt.py")
hunt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hunt)

BAD = "def share(part, whole):\n    return part / whole\n"
GOOD = BAD.replace("part / whole", "part / whole if whole else 0")
TEST = "# stats.py:2: {}\nimport unittest\nfrom stats import share\n\nclass T(unittest.TestCase):\n    def test_it(self):\n        self.assertEqual({}, {})\n"


def commit(repo, title, files):
    for name, text in files.items():
        (repo / name).parent.mkdir(parents=True, exist_ok=True)
        (repo / name).write_text(text)
    env = {**{f"GIT_{w}_{k}": v for w in ("AUTHOR", "COMMITTER") for k, v in (("NAME", "t"), ("EMAIL", "t@example.org"))}, "PATH": "/usr/bin:/bin"}
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True, env=env)
    subprocess.run(["git", "-C", str(repo), "commit", "-qm", title], check=True, env=env)
    return subprocess.run(["git", "-C", str(repo), "rev-parse", "HEAD"], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def world(tmp_path):
    repo, box = tmp_path / "repo", tmp_path / "box"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    commit(repo, "start", {"stats.py": BAD, "names.py": "A = 1\n", "tests/__init__.py": ""})
    commit(repo, "fix: names", {"names.py": "A = 2\n", "tests/test_names.py": "\n"})

    def go(step, *args):
        return hunt.main(["--dir", str(box), step, *map(str, args)])
    first = ("--repo", repo, "--tests", f"{sys.executable} -m unittest {{files}}")
    return type("W", (), {"go": staticmethod(go), "first": first, "box": box, "repo": repo, "book": staticmethod(lambda: json.loads((box / "book.json").read_text()))})


def work(world, n=0):
    return world.box / "work" / world.book()["starts"][n]["id"]


def test_it_starts_where_the_team_last_repaired_something_and_not_twice(world):
    world.go("start", *world.first)
    s, = world.book()["starts"]
    task = (work(world) / "task.md").read_text()
    assert s["files"] == ["names.py"] and "Start from: names.py" in task
    assert not (work(world) / "code/.git").exists()                       # nothing to look the answer up in
    with pytest.raises(SystemExit, match="not used before"):
        world.go("start", *world.first)
    commit(world.repo, "fix: names again", {"names.py": "A = 3\n"})
    with pytest.raises(SystemExit, match="not used before"):              # another fix, the same file
        world.go("start", *world.first)


def test_only_what_fails_twice_is_kept_and_the_rest_is_named(world, capsys):
    world.go("start", *world.first, "--from", "stats.py")
    out = work(world) / "out"
    (out / "test_zero.py").write_text(TEST.format("a whole of 0 crashes", "share(0, 0)", 0))
    (out / "test_half.py").write_text(TEST.format("halves are wrong", "share(1, 2)", 0.5))
    (out / "test_lost.py").write_text("no claim here\n")
    world.go("take")
    assert "not finished" in capsys.readouterr().out and world.book()["found"] == []
    (out / "DONE").write_text("9 tried, 3 kept\n")
    world.go("take")
    said = capsys.readouterr().out
    assert [f["test"] for f in world.book()["found"]] == ["test_zero.py"]
    assert "test_half.py: it does not fail every time" in said and "test_lost.py: its first line" in said
    assert "a whole of 0 crashes" in (world.box / "found.md").read_text()
    world.go("start", *world.first)                                        # the next hunter is told
    assert "a whole of 0 crashes" in (work(world, 1) / "task.md").read_text()


def test_it_names_the_commit_that_put_a_fault_right(world, capsys):
    script = world.box.parent / "agent.py"                                 # any agent: here a script that reads its task
    script.write_text(f"import pathlib, sys\nout = pathlib.Path(sys.argv[1]).parent / 'out'\n(out / 'test_zero.py').write_text({TEST.format('a whole of 0 crashes', 'share(0, 0)', 0)!r})\n(out / 'DONE').write_text('1 tried, 1 kept')\n")
    world.go("start", *world.first, "--from", "stats.py", "--agent", f"{sys.executable} {script} {{task}}")
    with pytest.raises(SystemExit, match="the very code these were found on"):
        world.go("again")                                                  # "nothing was put right" would be a false answer
    commit(world.repo, "feat: more names", {"names.py": "A = 3\n"})
    capsys.readouterr()
    world.go("again")
    assert "1 not shown fixed" in capsys.readouterr().out
    cure = commit(world.repo, "handle an empty whole", {"stats.py": GOOD})
    commit(world.repo, "feat: other names", {"names.py": "A = 4\n"})
    world.go("again")
    f, = world.book()["found"]
    assert f["gone"]["commit"] == cure and "handle an empty whole" in (world.box / "found.md").read_text()


def test_a_test_that_breaks_on_drift_is_not_counted_as_the_fault_living_on(world, capsys):
    world.go("start", *world.first, "--from", "stats.py", "--agent", "false")   # we fill the proof ourselves
    out = (world.box / "work" / world.book()["starts"][0]["id"] / "out")
    (out / "test_zero.py").write_text(TEST.format("a whole of 0 crashes", "share(0, 0)", 0))
    (out / "DONE").write_text("1 kept")
    world.go("take")
    capsys.readouterr()
    # the code base moves: share() is renamed, so the proof's import now fails for a reason that is not the fault
    commit(world.repo, "rename share to ratio", {"stats.py": GOOD.replace("share", "ratio")})
    world.go("again")
    assert "0 put right since" in capsys.readouterr().out
    assert world.book()["found"][0].get("stale") and "no longer fits" in (world.box / "found.md").read_text()


def test_rank_sorts_the_worst_to_the_top_and_keeps_the_reason(world, capsys):
    world.go("start", *world.first, "--from", "stats.py")
    out = (world.box / "work" / world.book()["starts"][0]["id"] / "out")
    for n, say in (("test_lose.py", "a whole of 0 crashes"), ("test_cosm.py", "the label reads wrong")):
        (out / n).write_text(TEST.format(say, "share(0, 0)" if n == "test_lose.py" else "share(1, 2)", 0 if n == "test_lose.py" else 999))
    (out / "DONE").write_text("2 kept")
    world.go("take")
    found = {f["say"]: f["id"] for f in world.book()["found"]}
    ans = world.box.parent / "weigh.json"
    import json as J
    ans.write_text(J.dumps([
        {"id": found["a whole of 0 crashes"], "reach": True, "on": True, "loss": "money", "why": "a buyer cannot pay"},
        {"id": found["the label reads wrong"], "reach": False, "on": True, "loss": "none", "why": "only a staff-only label"},
    ]))
    world.go("rank", "--answers", str(ans))
    said = capsys.readouterr().out
    assert "act now: 1" in said and "later: 1" in said
    md = (world.box / "found.md").read_text()
    assert md.index("ACT NOW") < md.index("a buyer cannot pay") < md.index("LATER")   # worst first, reason kept


def test_rank_will_not_call_an_unweighed_fault_low(world):
    world.go("start", *world.first, "--from", "stats.py")
    out = (world.box / "work" / world.book()["starts"][0]["id"] / "out")
    (out / "test_zero.py").write_text(TEST.format("a whole of 0 crashes", "share(0, 0)", 0))
    (out / "DONE").write_text("1 kept")
    world.go("take")
    import json as J
    ans = world.box.parent / "weigh.json"
    ans.write_text(J.dumps([]))
    with pytest.raises(SystemExit, match="unweighed fault is not a low one"):
        world.go("rank", "--answers", str(ans))


def test_an_agent_that_breaks_off_leaves_the_hunt_open(world, capsys):
    world.go("start", *world.first, "--agent", "false")
    assert "the agent ended with 1" in capsys.readouterr().out
    assert world.book()["starts"][0]["state"] == "open"
    assert "Nothing is known about these" in (world.box / "found.md").read_text()


def test_a_clean_copy_is_made_ready_or_nothing_starts(world):
    world.go("start", *world.first, "--setup", "cp {repo}/names.py ready.py")
    assert (work(world) / "code/ready.py").exists()
    with pytest.raises(SystemExit, match="--setup failed"):
        world.go("start", *world.first, "--from", "stats.py", "--setup", "echo no packages; exit 3")


def test_bar_learns_the_teams_escalated_classes_and_flags_only_matching_open_faults(world):
    # a history where the team escalates security and access to releases, but treats a price tweak as routine
    commit(world.repo, "[SECURITY] fix auth bypass on login (CVE-2099-1)", {"a.py": "1\n"})
    commit(world.repo, "[SECURITY] add missing permission check on token (CVE-2099-2)", {"a.py": "2\n"})
    commit(world.repo, "[SECURITY] escape question answers to stop xss (CVE-2099-3)", {"a.py": "3\n"})
    commit(world.repo, "fix: adjust invoice price rounding", {"a.py": "4\n"})
    world.go("bar", "--repo", world.repo, "--before", "2099-01-01", "--min-esc", "2")
    learned = json.loads((world.box / "bar.json").read_text())
    assert "security" in learned["escalated"] and "money" not in learned["escalated"]

    # two still-open faults: one in a class they escalate, one a plain price bug they do not
    book = {"starts": [], "found": [
        {"id": "sec1", "path": "src/login.py", "line": 10, "say": "login lets a disabled account in", "test": "t_sec.py",
         "day": "2026-01-01", "base": "abcdef1234", "rank": {"reach": True, "on": True, "loss": "access", "why": "anyone gets in", "class": "security"}},
        {"id": "px1", "path": "src/cart.py", "line": 20, "say": "a rounding error shows the wrong total", "test": "t_px.py",
         "day": "2026-01-01", "base": "abcdef1234", "rank": {"reach": True, "on": True, "loss": "money", "why": "off by a cent", "class": "money"}},
    ]}
    (world.box / "book.json").write_text(json.dumps(book))
    world.go("list")
    md = (world.box / "found.md").read_text()
    assert "clear repo's own bar" in md                      # the headline naming the repo and the count
    sec_line = next(ln for ln in md.splitlines() if "src/login.py" in ln)
    px_line = next(ln for ln in md.splitlines() if "src/cart.py" in ln)
    assert "clears repo's bar (security)" in sec_line         # the security fault is flagged
    assert "⚑" not in px_line                                 # the plain price fault is not


def test_floor_surfaces_a_reachable_security_fault_even_when_not_the_teams_pattern(world):
    # a team whose whole history shows no security escalation at all: the bar cannot learn "security"
    commit(world.repo, "fix: correct a button alignment", {"a.py": "1\n"})
    commit(world.repo, "fix: tidy up a log message", {"a.py": "2\n"})
    world.go("bar", "--repo", world.repo, "--before", "2099-01-01", "--min-esc", "2")
    learned = json.loads((world.box / "bar.json").read_text())
    assert "security" not in learned["escalated"]             # nothing in their record to escalate it

    # a reachable security fault they have no pattern for, and a cosmetic bug that is not a floor class
    book = {"starts": [], "found": [
        {"id": "xss1", "path": "src/search.py", "line": 5, "say": "search echoes the query unescaped", "test": "t_xss.py",
         "day": "2026-01-01", "base": "abcdef1234", "rank": {"reach": True, "on": True, "loss": "data", "why": "script runs in a shopper's page", "class": "security"}},
        {"id": "ui1", "path": "src/list.py", "line": 9, "say": "a column sorts the wrong way", "test": "t_ui.py",
         "day": "2026-01-01", "base": "abcdef1234", "rank": {"reach": True, "on": True, "loss": "none", "why": "mildly annoying", "class": "ui"}},
    ]}
    (world.box / "book.json").write_text(json.dumps(book))
    world.go("list")
    md = (world.box / "found.md").read_text()
    xss_line = next(ln for ln in md.splitlines() if "src/search.py" in ln)
    ui_line = next(ln for ln in md.splitlines() if "src/list.py" in ln)
    assert "⚑!" in xss_line and "whatever the team's pattern" in xss_line   # surfaced by the floor, labelled as such
    assert "flagged (⚑!) whether or not it is repo's pattern" in md         # the floor headline appears
    assert "⚑" not in ui_line                                               # a cosmetic bug is not floored


def test_domain_discovery_widens_the_floor_for_a_finance_repo(world):
    # a repo whose dependencies mark it as finance, with no security or money escalation anywhere in its history
    commit(world.repo, "initial", {"requirements.txt": "django\nstripe==7.0\nledger-cli\n", "a.py": "1\n"})
    commit(world.repo, "fix: correct a label", {"a.py": "2\n"})
    world.go("bar", "--repo", world.repo, "--before", "2099-01-01", "--min-esc", "2")
    learned = json.loads((world.box / "bar.json").read_text())
    assert learned["domain"] == "finance"                     # inferred from the dependencies, not hand-set
    assert "money" in learned["floor"] and "integrity" in learned["floor"]

    # a reachable money fault they have no escalation pattern for: the floor catches it because the space is finance
    book = {"starts": [], "found": [
        {"id": "pay1", "path": "src/pay.py", "line": 3, "say": "a refund can exceed the captured amount", "test": "t_pay.py",
         "day": "2026-01-01", "base": "abcdef1234", "rank": {"reach": True, "on": True, "loss": "money", "why": "money leaves that should not", "class": "money"}},
    ]}
    (world.box / "book.json").write_text(json.dumps(book))
    world.go("list")
    pay_line = next(ln for ln in (world.box / "found.md").read_text().splitlines() if "src/pay.py" in ln)
    assert "⚑!" in pay_line and "money" in pay_line           # floored for the space, not for their pattern
