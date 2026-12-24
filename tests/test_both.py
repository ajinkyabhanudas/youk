import json
import random
import re
import shutil
import subprocess
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(not shutil.which("node"), reason="needs node")
FOLDER = Path(__file__).resolve().parents[1] / "next" / "both"


def records(tmp_path, pattern=True, rows=240, untried=False):
    """Calling helps customers who went quiet recently and nobody else (or, without a pattern, makes no difference anywhere)."""
    rng, past = random.Random(4), []
    for i in range(rows):
        r = {"id": f"p{i}", "since": rng.choice(["days", "months"]), "town": rng.choice(["north", "south", "east"]), "done": rng.choice(["call", "nothing"])}
        if untried and r["since"] == "months" and r["done"] == "call":
            r["done"] = "nothing"
        r["result"] = rng.gauss(10, 2) + (20 if pattern and r["done"] == "call" and r["since"] == "days" else 0)
        past.append(r)
    opened = [{"id": f"o{i}", "since": "days" if i % 4 == 0 else "months", "town": "north"} for i in range(16)]
    f = tmp_path / "records.json"
    f.write_text(json.dumps({"past": past, "open": opened, "actions": [{"name": "call", "minutes": 10}], "minutes_per_week": 40}))
    return f


def run(*args):
    return subprocess.run(["node", FOLDER / "payoff.js", *map(str, args)], capture_output=True, text=True)


def check(tmp_path, records_file, items):
    week = tmp_path / "week.json"
    week.write_text(json.dumps([[i, "call"] for i in items]))
    return run(records_file, "--check", week).stdout


def test_it_finds_who_the_action_works_on_and_spends_the_week_there(tmp_path):
    f, plan = records(tmp_path), tmp_path / "plan.json"
    out = run(f, "--plan", plan).stdout
    assert "since" in out and "WEAK" not in out
    assert {x[0] for x in json.loads(plan.read_text())} == {"o0", "o4", "o8", "o12"}


def test_the_check_tells_a_week_that_earns_from_one_that_does_not(tmp_path):
    f = records(tmp_path)
    assert "still earns" in check(tmp_path, f, ["o0", "o4", "o8", "o12"])
    assert "LOSES THE MONEY" in check(tmp_path, f, ["o1", "o2", "o3", "o5"])


def test_records_without_a_pattern_are_called_weak_and_nothing_is_said_to_earn(tmp_path):
    f = records(tmp_path, pattern=False)
    assert "WEAK" in run(f).stdout
    out = check(tmp_path, f, ["o0"])
    assert "still earns" not in out and "too weak to say" in out


def test_an_untried_action_is_never_recommended(tmp_path):
    f, plan = records(tmp_path, untried=True), tmp_path / "plan.json"
    assert run(f, "--plan", plan).returncode == 0
    assert all(int(x[0][1:]) % 4 == 0 for x in json.loads(plan.read_text()))


def test_missing_values_do_not_stop_it_or_hide_the_pattern(tmp_path):
    f, plan = records(tmp_path), tmp_path / "plan.json"
    data = json.loads(f.read_text())
    for i, r in enumerate(data["past"]):
        r["amount"] = 100 + i % 7
        r["result"] = r["amount"] if r["result"] > 20 else 0
        r[["since", "town", "amount"][i % 3]] = None if i % 20 == 0 else r[["since", "town", "amount"][i % 3]]
    for i, r in enumerate(data["open"]):
        r["amount"] = None if i == 0 else 100
    f.write_text(json.dumps(data))
    out = run(f, "--plan", plan)
    assert "in proportion to amount" in out.stdout and {x[0] for x in json.loads(plan.read_text())} == {"o0", "o4", "o8", "o12"}


def test_without_rows_left_alone_it_says_it_cannot_tell(tmp_path):
    f = records(tmp_path)
    data = json.loads(f.read_text())
    data["past"] = [r for r in data["past"] if r["done"] == "call"]
    f.write_text(json.dumps(data))
    assert "nothing was done" in run(f).stdout


def test_with_no_records_it_claims_nothing_and_spreads_the_tries(tmp_path):
    f, plan = tmp_path / "records.json", tmp_path / "plan.json"
    actions = [{"name": "call", "minutes": 10}, {"name": "write", "minutes": 5}]
    f.write_text(json.dumps({"past": [], "open": [{"id": i, "kind": "a"} for i in range(20)], "actions": actions, "minutes_per_week": 60}))
    assert "TOO FEW" in run(f, "--plan", plan).stdout
    week = json.loads(plan.read_text())
    done = [x[1] for x in week]
    assert len({x[0] for x in week}) == len(week) < 20 and done.count("call") * 10 + done.count("write") * 5 == 60
    assert abs(done.count("call") * 10 - done.count("write") * 5) <= 10 and all(x[2] == 0 for x in week)


def test_unknown_items_stop_it_with_the_reason(tmp_path):
    week = tmp_path / "week.json"
    week.write_text('[["nobody", "call"]]')
    wrong = run(records(tmp_path), "--check", week)
    assert wrong.returncode and "nobody" in wrong.stderr


def test_it_learns_from_what_came_of_each_week(tmp_path):
    """The same call with new results in `past` changes the week, which is what lets a build get better on its own."""
    script = """
const P = require(process.argv[1]), past = [], open = [...Array(20)].map((_, i) => ({id: i, kind: i % 2 ? "new" : "old"}));
const add = (n, good) => { for (let i = 0; i < n; i++) { const kind = i % 2 ? "new" : "old", done = i % 4 < 2 ? "call" : "nothing"; past.push({kind, done, result: 10 + (i * 7) % 5 + (done === "call" && kind === good ? 20 : 0)}); } };
const kinds = () => [...new Set(P.week({past, open, actions: [{name: "call", minutes: 10}], minutes_per_week: 50}).week.map((w) => open[w.id].kind))].join();
add(60, "old"); const before = kinds(); add(600, "new"); console.log(before, kinds());"""
    done = subprocess.run(["node", "-e", script, str(FOLDER / "payoff.js")], capture_output=True, text=True)
    assert done.stdout.split() == ["old", "new"], done.stderr


def test_the_skill_names_only_files_that_are_there():
    text = (FOLDER / "SKILL.md").read_text()
    assert all((FOLDER / n).exists() for n in re.findall(r"`(?:node )?(payoff\.js|play\.js|USE\.md)", text))
