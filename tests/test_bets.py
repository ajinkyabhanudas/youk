"""The bets record, run on real git repositories with a stand-in model that sometimes lies."""
import importlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

BETS = Path(__file__).resolve().parent.parent / "next" / "bets"
GLOB = "teams/*/goals.md"
Q1 = "# Goals\n\n- Ship **alerts** for every project <TeamMember name=\"Ann Lee\" />\n- Raise activation from 20% to 30%\n\nNote: Ann drives this.\n"
Q2 = "# Goals\n\nLast quarter activation went from 20% to 24%.\n\n- Ship alerts, again\n"


def commit(repo, day, title, files):
    for name, text in files.items():
        path = repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text)
    when = f"{day}T12:00:00"
    env = os.environ | {"GIT_AUTHOR_DATE": when, "GIT_COMMITTER_DATE": when}
    who = ["-c", "user.name=Dev", "-c", "user.email=dev@example.com", "-c", "commit.gpgsign=false"]
    subprocess.run(["git", "-C", str(repo), "add", "-A"], check=True)
    subprocess.run(["git", "-C", str(repo), *who, "commit", "-qm", title], check=True, env=env)
    return subprocess.run(["git", "-C", str(repo), "log", "-1", "--format=%h"], check=True, capture_output=True, text=True).stdout.strip()


@pytest.fixture
def world(tmp_path, monkeypatch):
    repo = tmp_path / "company"
    repo.mkdir()
    subprocess.run(["git", "init", "-q", str(repo)], check=True)
    commit(repo, "2026-01-10", "goals", {"teams/core/goals.md": Q1})
    alerts = commit(repo, "2026-02-01", "feat(alerts): send alerts to every project", {"a.py": "1"})
    commit(repo, "2026-02-03", "fix: a login typo", {"b.py": "1"})
    commit(repo, "2026-04-10", "goals", {"teams/core/goals.md": Q2})
    monkeypatch.syspath_prepend(str(BETS))
    for name in ("bets", "model"):
        sys.modules.pop(name, None)
    bets = importlib.import_module("bets")
    say, seen = {}, []

    def fake(prompt):
        seen.append(prompt)
        name = next(n for n in ("read", "terms", "mark", "advise", "check") if prompt.startswith((BETS / "prompts" / f"{n}.md").read_text().split("{")[0][:60]))
        return "Here you are:\n" + json.dumps(say[name]) + "\nDone."

    monkeypatch.setattr(bets.model, "ask", fake)
    say["read"] = [
        {"goal": "Alerts for everybody", "quote": "Ship alerts for every project", "kind": "ship", "result": "", "target": False},
        {"goal": "Raise activation", "quote": "Raise activation from 20% to 30%", "kind": "number", "result": "activation from 20% to 30%", "target": True},
        {"goal": "Made up", "quote": "Launch a mobile app", "kind": "ship"},
    ]
    say["terms"] = {"2026Q1-000": ["alerts"], "2026Q1-001": ["activation"]}
    say["mark"] = [
        {"id": "2026Q1-000", "became": "shipped", "evidence": [alerts, "deadbeef"], "answer": "", "why": "alerts merged"},
        {"id": "2026Q1-001", "became": "shipped", "evidence": ["deadbeef"], "answer": "activation went from 20% to 24%", "why": "?"},
    ]
    say["check"] = [{"id": "2026Q2-000", "verdict": "holds", "fixed": ""}]
    file = tmp_path / "bets.json"

    def run(*args):
        return bets.main(["--file", str(file), *args])

    def read():
        return run("read", "--pages", str(repo), "--glob", GLOB, "--quarter", "2026Q1", "--on", "2026-02-15")

    def trace():
        return run("trace", "--code", str(repo), "--pages", str(repo), "--glob", GLOB, "--quarter", "2026Q1", "--from", "2026-01-01", "--to", "2026-03-31", "--later", "2026-04-15")

    return type("World", (), {"run": staticmethod(run), "read": staticmethod(read), "trace": staticmethod(trace), "say": say, "seen": seen, "repo": repo, "alerts": alerts,
                              "bets": staticmethod(lambda: json.loads(file.read_text())), "module": bets, "tmp": tmp_path})


def test_a_quote_that_is_not_on_the_page_is_refused(world, capsys):
    world.read()
    assert [b["goal"] for b in world.bets()] == ["Alerts for everybody", "Raise activation"]
    assert "1 refused" in capsys.readouterr().out
    assert world.bets()[1]["target"] is True


def test_names_never_reach_the_model(world):
    world.read()
    assert "Ann" not in world.seen[0] and "[person]" in world.seen[0]


def test_only_real_commits_count_and_a_claim_without_one_is_dropped(world):
    world.read()
    world.trace()
    alerts, activation = world.bets()
    assert (alerts["became"], alerts["evidence"]) == ("shipped", [world.alerts])
    assert (activation["became"], activation["evidence"]) == ("unknown", [])
    assert activation["answer"] == "activation went from 20% to 24%"


def test_an_answer_nobody_wrote_is_dropped(world):
    world.say["mark"][1]["answer"] = "activation reached 30%"
    world.read()
    world.trace()
    assert "answer" not in world.bets()[1]


def test_the_page_is_read_as_it_stood_that_day(world):
    world.read()
    assert "Raise activation" in world.seen[0] and "again" not in world.seen[0].split("The page:")[1]


def advised(world, **extra):
    world.read()
    world.trace()
    world.say["read"] = [{"goal": "Alerts again", "quote": "Ship alerts, again", "kind": "ship"}]
    world.run("read", "--pages", str(world.repo), "--glob", GLOB, "--quarter", "2026Q2", "--on", "2026-04-15")
    world.say["advise"] = [{"id": "2026Q2-000", "before": ["2026Q1-000"], "says": "Shipped once already.", "check": "Share of projects with an alert on", "by": "2026-07-01",
                            "stop": "Nobody turns one on", "call": "old question open", "why": "Same aim"} | extra]
    world.run("advise", "--quarter", "2026Q2")
    return world.bets()[-1]


def test_advice_rests_on_the_past(world):
    a = advised(world)["advice"]
    assert (a["call"], a["before"]) == ("old question open", ["2026Q1-000"])


def test_an_open_question_needs_a_real_past_goal(world):
    a = advised(world, before=["2025Q9-123"])["advice"]
    assert (a["call"], a["before"], a["says"]) == ("check missing", [], "")


@pytest.mark.parametrize(("verdict", "fixed", "says"), [("holds", "", "Shipped once already."), ("overstated", "Shipped in part.", "Shipped in part."), ("wrong", "", ""), (None, "", "")])
def test_a_second_reader_must_agree(world, verdict, fixed, says):
    world.say["check"] = [{"id": "2026Q2-000", "verdict": verdict, "fixed": fixed}]
    a = advised(world)["advice"]
    assert a["says"] == says and (a["call"] == "old question open") == bool(says)


def test_due_fails_until_somebody_answers(world, capsys):
    advised(world)
    assert world.run("due", "--on", "2026-06-30") == 0
    assert world.run("due", "--on", "2026-07-01") == 1
    assert "Share of projects with an alert on" in capsys.readouterr().out
    world.run("answer", "2026Q2-000", "41% of projects, up from 12%")
    assert world.run("due", "--on", "2026-07-01") == 0


def test_an_unknown_date_is_not_a_date(world):
    assert advised(world, by="soon")["advice"]["by"] == ""


def test_no_json_saves_nothing(world, monkeypatch):
    world.read()
    before = world.bets()
    monkeypatch.setattr(world.module.model, "ask", lambda p: "I would rather not.")
    with pytest.raises(SystemExit, match="Nothing was saved"):
        world.trace()
    assert world.bets() == before


def test_page_holds_the_data_and_cannot_be_broken_out_of(world):
    world.say["read"][0]["goal"] = "</script><script>alert(1)</script>"
    world.read()
    out = world.tmp / "r.html"
    world.run("page", "--company", "Acme", "--out", str(out), "--code", str(world.repo), "--since", "2026-01-01")
    html = out.read_text()
    assert "<script>alert(1)" not in html
    data = json.loads(re.search(r'id="data"[^>]*>(.*?)</script>', html, re.S)[1])
    assert data["output"][0] == {"month": "2026-01", "people": 1, "each": 1.0} and len(data["bets"]) == 2


def test_a_wrong_folder_says_so(world):
    with pytest.raises(SystemExit, match="No page matches"):
        world.run("read", "--pages", str(world.repo), "--glob", "nope/*", "--quarter", "2026Q1", "--on", "2026-02-15")


def counts(world, control, new):
    path = world.tmp / "counts.csv"
    path.write_text(f"group,customers,did\ncontrol,{control[0]},{control[1]}\nnew,{new[0]},{new[1]}\n")
    return world.run("measure", "2026Q2-000", str(path), "--base", "0.10", "--lift", "0.02")


@pytest.mark.parametrize(("control", "new", "says"), [
    ((6000, 600), (6000, 760), "Keep it"),
    ((6000, 600), (6000, 610), "no difference"),
    ((6000, 600), (6000, 480), "does harm"),
    ((900, 90), (900, 30), "does harm"),   # clear harm ends it early
])
def test_real_numbers_settle_a_bet(world, control, new, says):
    advised(world)
    counts(world, control, new)
    assert says in world.bets()[-1]["answer"]
    assert world.run("due", "--on", "2030-01-01") == 0


def test_an_early_lead_does_not_count(world, capsys):
    advised(world)
    counts(world, (900, 90), (900, 140))
    assert "Keep running" in capsys.readouterr().out and "answer" not in world.bets()[-1]


def test_a_broken_split_is_not_judged(world):
    advised(world)
    with pytest.raises(SystemExit, match="broken"):
        counts(world, (6000, 600), (4000, 600))


def test_what_was_not_built_has_no_answer(world):
    world.say["mark"][1] |= {"became": "not"}
    world.read()
    world.trace()
    assert "answer" not in world.bets()[1]


def test_brief_asks_for_the_check_and_refuses_without_one(world, capsys):
    advised(world)
    with pytest.raises(SystemExit, match="Nobody answers"):
        world.run("brief", "2026Q2-000")
    world.run("own", "2026Q2-000", "--who", "Head of Growth", "--sure", "60")
    capsys.readouterr()
    world.run("brief", "2026Q2-000", "--base", "0.1", "--lift", "0.02")
    out = capsys.readouterr().out
    assert "Share of projects with an alert on" in out and "in each group" in out and "behind a switch" in out
    with pytest.raises(SystemExit, match="no check yet"):
        world.run("brief", "2026Q1-000")


def test_how_sure_is_said_before_the_answer(world):
    advised(world)
    for wrong in ("0", "100"):
        with pytest.raises(SystemExit, match="1 to 99"):
            world.run("own", "2026Q2-000", "--who", "Head of Growth", "--sure", wrong)
    world.run("answer", "2026Q2-000", "it went up")
    with pytest.raises(SystemExit, match="has to be said before"):
        world.run("own", "2026Q2-000", "--who", "Head of Growth", "--sure", "90")


def test_who_answers_stays_off_the_model_and_survives_another_read(world):
    advised(world)
    world.run("own", "2026Q2-000", "--who", "Zebedee", "--sure", "60")
    again = ("read", "--pages", str(world.repo), "--glob", GLOB, "--quarter", "2026Q2", "--on", "2026-04-15")
    world.run(*again)
    world.run("advise", "--quarter", "2026Q2")
    assert not any("Zebedee" in p for p in world.seen)
    assert next(b for b in world.bets() if b["id"] == "2026Q2-000")["own"]["sure"] == 60
    world.say["read"] = []
    with pytest.raises(SystemExit, match="Nothing was saved"):
        world.run(*again)
    assert world.bets()[-1]["own"]["who"] == "Zebedee"


def test_account_sets_how_sure_against_what_came_of_it(world, capsys):
    advised(world)
    world.run("own", "2026Q2-000", "--who", "Zebedee", "--sure", "70")
    world.run("answer", "2026Q2-000", "no change", "--worked", "no")
    capsys.readouterr()
    world.run("account")
    out = capsys.readouterr().out
    assert "1 of 3 have all three" in out and "60-79% sure: 0 of 1 worked, 70% expected" in out
    assert "Under 20" in out and "Zebedee" not in out
