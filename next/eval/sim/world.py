"""Add up what a week of decisions earns. No model is involved.

python3 world.py check CASE            is the case usable?
python3 world.py score CASE plan.json  plan.json: [["item id", "action"], ...] in the order they would be done"""
import json
import sys
from pathlib import Path


def load(case):
    return [json.loads((Path(case) / f).read_text()) for f in ("data.json", "world.json")]


def result(data, world, plan):
    """Total for a plan: stops at the weekly minutes, one action per item, unknown ones refused."""
    minutes, left, done, total = {a["name"]: a["minutes"] for a in data["actions"]}, data["minutes_per_week"], set(), 0
    for item, action, *_ in plan:
        if item not in world["earns"] or action not in minutes:
            raise SystemExit(f"unknown: {item} / {action}")
        if item in done or minutes[action] > left:
            continue
        done.add(item)
        left -= minutes[action]
        total += world["earns"][item].get(action, 0)
    return total


def best(data, world):
    """Best possible total: every item gets one action or none, within the minutes."""
    top = [0] * (data["minutes_per_week"] + 1)
    for earns in world["earns"].values():
        new = top[:]
        for a in data["actions"]:
            for m in range(a["minutes"], len(top)):
                new[m] = max(new[m], top[m - a["minutes"]] + earns.get(a["name"], 0))
        top = new
    return top[-1]


def lift(data, world, plan):
    today = result(data, world, world["today"])
    return (result(data, world, plan) - today) / (best(data, world) - today)


def main():
    what, case = sys.argv[1:3]
    data, world = load(case)
    if what == "score":
        plan = json.loads(Path(sys.argv[3]).read_text())
        print(json.dumps({"result": result(data, world, plan), "today": result(data, world, world["today"]), "best": best(data, world), "lift": round(lift(data, world, plan), 2)}))
        return
    ids = {i["id"] for i in data["open"]}
    problems = [t for bad, t in [
        (ids != set(world["earns"]), "open items and world.json do not match"),
        (not 25 <= len(ids) <= 60, "25 to 60 open items"),
        (len(data["past"]) < 100, "at least 100 past items"),
        (best(data, world) <= 0 or result(data, world, world["today"]) > 0.6 * best(data, world), "today's habit must earn at most 60% of the best"),
        (lift(data, world, world["obvious"]) > 0.35, "the obvious plan must reach at most 35% lift"),
        (lift(data, world, world["rule"]) < 0.75, "the plan from the hidden rule must reach at least 75% lift"),
    ] if bad]
    print("OK" if not problems else "NOT USABLE: " + "; ".join(problems))
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
