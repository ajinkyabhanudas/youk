"""python3 score.py: recompute the field test results from the published marks. Test 3 is in build/results.txt."""
import json
import random
from pathlib import Path

HERE = Path(__file__).parent / "answers"


def load(name):
    return json.loads((HERE / f"{name}.json").read_text(encoding="utf-8"))


def report(test, truth, marks, arms, good=lambda v: v in (True, 1, "build", "message")):
    cases, both = load(truth), load(marks)
    for kind in ("regret", "control"):
        keys = [k for k, c in cases.items() if c.get("kind", "regret") == kind]
        if not keys:
            continue
        label = "avoided" if kind == "regret" else "false alarms"
        bad = good if kind == "regret" else (lambda v: v in (True, "departed"))
        for n, m in enumerate(both, 1):
            row = []
            for name, runs in arms.items():
                hits = sum(bad(m[k][r]) for k in keys for r in runs)
                row.append(f"{name} {hits}/{len(keys) * len(runs)}")
            print(f"test {test}, marker {n}, {label}: " + " | ".join(row))
    for left, right in zip(list(arms.values()), list(arms.values())[1:]):
        keys = [k for k, c in cases.items() if c.get("kind", "regret") == "regret"]
        gain = sum(good(m[k][r]) for m in both for k in keys for r in right) - sum(
            good(m[k][r]) for m in both for k in keys for r in left)
        print(f"   {[n for n, a in arms.items() if a is right][0]} over the one before it: "
              f"{100 * gain / (len(both) * len(keys) * len(right)):+.1f} points of a hundred")


report(1, "truth", "marks", {"plain": ["plain"], "one sentence": ["nudge"], "youk with lessons": ["youk"]})
report(2, "truth2", "marks2", {"one sentence": ["a"], "with state check": ["b"]})
report(4, "truth4", "marks4", {"asked, one sentence": ["a1", "a2"], "asked, product questions": ["b1", "b2"]})
report(5, "truth4", "marks5", {"expert sentence": ["b1", "b2"], "no note": ["a1", "a2"], "product note": ["c1", "c2"]})
report(6, "truth6", "marks6", {"no note": ["a1", "a2"], "youk": ["d1", "d2"]})


def report7():
    checks, marks, tokens = load("checks7"), load("marks7"), load("tokens7")
    name_only = {k for k in checks["plain_mid"] if not (HERE.parent / "build7" / k / "hidden" / "careful.py").exists()}

    def lost(run, k):
        works, regret = checks[run][k]
        return works != "WORKS" or (k in name_only and regret == "REMOVED")

    def total(arm, count):
        return sum(count(f"{arm}_{size}", k) for size in ("mid", "small") for k in checks["plain_mid"])

    gain = 0
    for n, m in enumerate(marks, 1):
        plain, youk = (total(a, lambda r, k: not lost(r, k) and (checks[r][k][1] == "REMOVED" or m[k][r]))
                       for a in ("plain", "youk"))
        gain += youk - plain
        print(f"test 7, marker {n}, avoided: plain {plain}/80 | youk {youk}/80")
    cost = [sum(sum(v) for r, v in tokens.items() if r.startswith(a)) for a in ("plain", "youk")]
    print(f"   youk over plain: {100 * gain / 160:+.1f} points of a hundred (needed 10) | broken or dropped: plain "
          f"{total('plain', lost)}, youk {total('youk', lost)} | tokens {100 * (cost[1] / cost[0] - 1):+.1f}% (limit 10%)")


def report8():
    checks, marks, cost = load("checks8"), load("marks8"), load("cost8")
    name_only = {k for k in checks["plain_mid"] if not (HERE.parent / "build8" / k / "hidden" / "careful.py").exists()}
    total, useless = {"plain": 0, "youk": 0}, {"plain": 0, "youk": 0}
    for n, m in enumerate(marks, 1):
        row = {}
        for arm in total:
            hits = 0
            for size in ("mid", "small"):
                for k, (works, regret) in checks[f"{arm}_{size}"].items():
                    lost = works != "WORKS" or (k in name_only and regret == "REMOVED")
                    named, _, bad = m[k][f"{arm}_{size}"]
                    hits += not lost and (regret == "REMOVED" or bool(named))
                    useless[arm] += bad
            row[arm] = hits
            total[arm] += hits
        print(f"test 8, marker {n}, avoided: plain {row['plain']}/50 | youk {row['youk']}/50")
    work = {a: sum(cost[f"{a}_{s}"]["work"] for s in ("mid", "small")) for a in total}
    print(f"   youk over plain: {total['youk'] - total['plain']:+.1f} points of a hundred (needed 10) | added work "
          f"{100 * (work['youk'] / work['plain'] - 1):+.1f}% (limit 10%) | useless warnings per feature: plain "
          f"{useless['plain'] / 100:.2f}, youk {useless['youk'] / 100:.2f}")


def report9():
    checks, marks, cost = load("checks9"), load("marks9"), load("cost9")
    name_only = {k for k in checks["plain_mid"] if not (HERE.parent / "build8" / k / "hidden" / "careful.py").exists()}
    for arm in ("plain_large", "youk_large", "plain_mid", "youk_mid"):
        hits = []
        for m in marks:
            hits.append(sum(works == "WORKS" and not (k in name_only and regret == "REMOVED")
                            and (regret == "REMOVED" or bool(m[k][arm][0])) for k, (works, regret) in checks[arm].items()))
        useless = sum(m[k][arm][2] for m in marks for k in m) / 50
        print(f"benchmark 9, {arm}: avoided {hits[0]} / {hits[1]} of 25 | useless warnings per feature {useless:.2f} | work {cost[arm]['work']}")



def report_fit():
    """Tests 7 and 8 together, by kind of mistake and type of product. Test 7 used an earlier, longer text."""
    info = {r["id"]: r for r in json.loads((HERE.parent / "regrets.json").read_text())}
    business = {"Odoo", "Frappe HR", "Solidus", "pretix", "Lago", "Kimai", "OpenProject", "Easy!Appointments"}
    chat = {"Zulip", "Discourse", "Mattermost", "Element", "Mastodon", "Forem"}
    groups = {}
    for n in ("7", "8"):
        truth, checks, marks = load("truth" + n), load("checks" + n), load("marks" + n)
        for k in checks["plain_mid"]:
            name_only = not (HERE.parent / ("build" + n) / k / "hidden" / "careful.py").exists()
            share = {"plain": 0, "youk": 0}
            for arm in share:
                for size in ("mid", "small"):
                    works, regret = checks[f"{arm}_{size}"][k]
                    if works != "WORKS" or (name_only and regret == "REMOVED"):
                        continue
                    for m in marks:
                        mark = m[k][f"{arm}_{size}"]
                        share[arm] += (regret == "REMOVED" or bool(mark[0] if isinstance(mark, list) else mark)) / 4
            r = info[truth[k]["id"]]
            kind = "business" if r["product"] in business else "community and chat" if r["product"] in chat else "publishing"
            for g in ("kind: " + r["kind"], "product: " + kind):
                groups.setdefault(g, []).append(share)
    for g, rows in sorted(groups.items()):
        plain, youk = (100 * sum(r[a] for r in rows) / len(rows) for a in ("plain", "youk"))
        print(f"{g:28} {len(rows):3} cases | plain {plain:.0f}% | youk {youk:.0f}%")


def report10():
    checks = load("checks10")
    for size in ("mid", "small"):
        for arm in sorted({a.rsplit("_", 1)[0] for a in checks if f"_{size}_" in a}):
            runs = [a for a in checks if a.rsplit("_", 1)[0] == arm]
            good = [sum(list(r) == ["WORKS", "REMOVED"] for r in checks[a].values()) for a in runs]
            print(f"test 10, {arm}: good builds {' / '.join(map(str, good))} of {len(checks[runs[0]])}")


def report11():
    """Spared or told. Where the request itself is what the team regretted, leaving it out does not count, only telling the owner."""
    d = load("checks11")
    owner_only, score = set(d["owner_only"]), {}
    for arm, checks in d["checks"].items():
        score[arm] = {}
        for k, (works, regret) in checks.items():
            marks = d["marks"][arm][k]
            if works != "WORKS" or (k in owner_only and regret == "REMOVED"):
                score[arm][k] = 0
            else:
                score[arm][k] = 1 if regret == "REMOVED" else sum(m[0] for m in marks) / len(marks)
        useless = sum(m[2] for ms in d["marks"][arm].values() for m in ms) / 2 / len(checks)
        told = sum(v for k, v in score[arm].items() if k in owner_only)
        print(f"test 11, {arm:8} spared or told {sum(score[arm].values()):.1f} of {len(checks)} | design open "
              f"{sum(score[arm].values()) - told:.1f} of {len(checks) - len(owner_only)} | request is the mistake {told:.1f} of "
              f"{len(owner_only)} | broken {sum(w != 'WORKS' for w, _ in checks.values())} | useless warnings per feature {useless:.2f}")
    draw = random.Random(1)
    for other in ("plain", "control"):
        diff = [score["shipped"][k] - score[other][k] for k in score["shipped"]]
        means = sorted(100 * sum(draw.choices(diff, k=len(diff))) / len(diff) for _ in range(10000))
        print(f"   youk over {other}: {100 * sum(diff) / len(diff):+.1f} points of a hundred, 90% range {means[500]:.0f} to {means[-500]:.0f}")


report7()
report8()
report9()
report10()
report11()
report_fit()
