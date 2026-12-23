"""Find what has actually paid off in an owner's past records, and what it says about the open items. Needs only Python. Sends nothing anywhere.

python3 payoff.py records.json [--done done] [--result result] [--nothing nothing] [--plan plan.json] [--check week.json] [--per field]

records.json: {"past": [rows with what was done and what came of it], "open": [rows], "actions": [{"name", "minutes"}], "minutes_per_week": N}. Only "past" is required.
--check scores a week somebody chose ([["item id", "action"], ...]) against the best plan: run it after every change to a build, to see whether the build still earns.
--per is for when several open items belong to one person: at most one action each.
It tries every one and two fields together, keeps the ones that best predict weeks they were not fitted on, and prints what each action added over doing nothing.
It shows what went with better results, not proof of cause: if people only called customers who were about to pay, calling will look better than it is."""
import argparse
import itertools
import json
import random
from collections import defaultdict
from pathlib import Path

SHRINK = 3  # a group with few rows is pulled towards the average by this many rows
TRIED = 3  # fewer rows than this and it is called untried: never recommended, since people mostly try things where they expect them to work

SHUFFLES = 19  # the pattern must beat this many shuffled copies of the records, so chance passes 1 time in 20
SURE = 1.3  # a gain must be this many times its own uncertainty before it is recommended


def cutter(rows, field):
    """How to turn a field into a few groups; None if it cannot be grouped."""
    vals = [r.get(field) for r in rows if r.get(field) is not None]
    if len(set(map(str, vals))) < 2:
        return None
    if all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals) and len(set(vals)) > 6:
        s = sorted(vals)
        a, b = s[len(s) // 3], s[2 * len(s) // 3]
        return lambda r: "unknown" if r.get(field) is None else f"under {a:g}" if r[field] < a else f"{a:g} to {b:g}" if r[field] < b else f"{b:g} or more"
    return (lambda r: str(r.get(field))) if len(set(map(str, vals))) <= 12 else None


def fit(rows, cuts, a):
    """Average result (per unit of a.scale if set) for each group and action, pulled towards the action's average."""
    total, group = defaultdict(lambda: [0, 0]), defaultdict(lambda: [0, 0])
    for r in rows:
        y, w = float(r[a.result]), float(r[a.scale]) if a.scale else 1.0
        for d, k in ((total, r[a.done]), (group, (tuple(c(r) for c in cuts), r[a.done]))):
            d[k][0] += y * w
            d[k][1] += w * w
    unit = (sum(float(r[a.scale]) ** 2 for r in rows) / len(rows)) if a.scale else 1.0
    base = sum(t[0] for t in total.values()) / max(sum(t[1] for t in total.values()), 1e-9)
    mean = {k: (t[0] + base * unit) / (t[1] + unit) for k, t in total.items()}
    return lambda r, act: (group[g][0] + SHRINK * unit * mean.get(act, base)) / (group[g][1] + SHRINK * unit) if (g := (tuple(c(r) for c in cuts), act)) in group else mean.get(act, base)


def error(rows, cuts, a, folds=5):
    out = 0
    for f in range(folds):
        model = fit([r for i, r in enumerate(rows) if i % folds != f], cuts, a)
        out += sum((float(r[a.result]) - model(r, r[a.done]) * (float(r[a.scale]) if a.scale else 1)) ** 2 for i, r in enumerate(rows) if i % folds == f)
    return out / len(rows)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("records")
    p.add_argument("--done", default="done")
    p.add_argument("--result", default="result")
    p.add_argument("--nothing", default="nothing")
    p.add_argument("--plan", help="write the best use of this week's minutes here")
    p.add_argument("--check", help="a chosen week to score against the best one")
    p.add_argument("--per", help="field that names the person: at most one action for each")
    a = p.parse_args()
    data = json.loads(Path(a.records).read_text())
    past = [r for r in data["past"] if r.get(a.done) is not None and r.get(a.result) is not None]
    if len(past) < 40:
        raise SystemExit(f"only {len(past)} past rows with an action and a result: too few to learn from. Say so; do not guess.")
    known = {k for r in data.get("open", []) for k in r} if data.get("open") else {k for r in past for k in r}
    fields = [f for f in past[0] if f in known and f not in (a.done, a.result, "id", "week")]
    cuts = {f: c for f in fields if (c := cutter(past, f))}
    scales = [None] + [f for f in fields if all(isinstance(r.get(f), (int, float)) and r[f] > 0 for r in past)]
    combos = [c for n in (1, 2) for c in itertools.combinations(cuts, n)]
    flat = argparse.Namespace(**{**vars(a), "scale": None})

    def search(rows):
        found = []
        for scale in scales:
            here = argparse.Namespace(**{**vars(a), "scale": scale})
            found += [(error(rows, [cuts[f] for f in c], here), c, scale) for c in combos]
        return sorted(found, key=lambda t: t[0])

    tried, blind, rng = search(past), error(past, [], flat), random.Random(1)
    err, combo, a.scale = tried[0]
    by_action = defaultdict(list)
    for i, r in enumerate(past):
        by_action[r[a.done]].append(i)
    beaten = 0
    for _ in range(SHUFFLES):
        copy = [dict(r) for r in past]
        for idx in by_action.values():
            mixed = [past[i][a.result] for i in idx]
            rng.shuffle(mixed)
            for i, y in zip(idx, mixed):
                copy[i][a.result] = y
        if min(error(copy, [cuts[f] for f in c], flat) for c in combos) / error(copy, [], flat) <= err / blind:
            beaten += 1
            break
    print(f"{len(past)} past rows. Best guide to the result: {' + '.join(combo)}{f', in proportion to {a.scale}' if a.scale else ''}")
    print(f"On rows it was not fitted on, it explains {max(0, 1 - err / blind):.0%} of the differences that the action alone does not.")
    other = next((t for t in tried if not set(t[1]) & set(combo)), None)
    if other:
        print(f"Next best, using other fields: {' + '.join(other[1])} ({max(0, 1 - other[0] / blind):.0%}).")
    if beaten:
        combo, a.scale = (), None
        print("WEAK: shuffled records look just as good, so this could be chance. Tell the owner the records do not show who or what an action works on, and do not build on a pattern.")
    use, model = [cuts[f] for f in combo], fit(past, [cuts[f] for f in combo], a)
    minutes = {x["name"]: x["minutes"] for x in data.get("actions", [])} or {d: 1 for d in {r[a.done] for r in past} if d != a.nothing}
    count, example = defaultdict(int), {}
    for r in past:
        g = tuple(c(r) for c in use)
        count[g, r[a.done]] += 1
        example.setdefault(g, r)
    size = lambda r: float(r[a.scale]) if a.scale else 1.0  # noqa: E731
    spread = (sum((float(r[a.result]) / size(r) - model(r, r[a.done])) ** 2 for r in past) / len(past)) ** 0.5
    shown = lambda g, act: min(count[g, act], count[g, a.nothing]) >= TRIED  # noqa: E731
    sure = lambda g, act: shown(g, act) and model(example[g], act) - model(example[g], a.nothing) > SURE * spread * (1 / count[g, act] + 1 / count[g, a.nothing]) ** 0.5  # noqa: E731
    add = lambda r, act: 0 if not sure(tuple(c(r) for c in use), act) else (model(r, act) - model(r, a.nothing)) * (float(r[a.scale]) if a.scale else 1)  # noqa: E731
    print(f"\nWhat each action added over doing nothing{f', per unit of {a.scale}' if a.scale else ''} (rows seen):")
    for g in sorted(example):
        cells = [f"{act}: {model(example[g], act) - model(example[g], a.nothing):+.2f} ({count[g, act]}){'' if sure(g, act) else ' no clear gain'}" if shown(g, act) else f"{act}: untried ({count[g, act]})" for act in minutes]
        print(f"  {' / '.join(g) or 'all'} | " + " | ".join(cells) + f" | nothing ({count[g, a.nothing]})")
    if not (a.plan or a.check) or not data.get("open"):
        return
    left = data.get("minutes_per_week", sum(minutes.values()) * len(data["open"]))
    people = defaultdict(list)
    for r in data["open"]:
        people[r[a.per] if a.per else r["id"]].append(r)
    top = [(0.0, ())] * (left + 1)
    for rows in people.values():
        new = top[:]
        for r, (act, m) in itertools.product(rows, minutes.items()):
            gain = add(r, act)
            for t in range(m, left + 1) if gain > 0 else ():
                if top[t - m][0] + gain > new[t][0]:
                    new[t] = (top[t - m][0] + gain, top[t - m][1] + ((r["id"], act, round(gain, 2)),))
        top = new
    plan = sorted(top[-1][1], key=lambda x: -x[2] / minutes[x[1]])
    worth = sum(x[2] for x in plan)
    if a.plan:
        Path(a.plan).write_text(json.dumps([list(x) for x in plan]))
        print(f"\nBest use of {left} minutes on the {len(data['open'])} open items: {len(plan)} actions, expected to add {worth:g}. Written to {a.plan}.")
    if a.check:
        rows, got, used, done = {r["id"]: r for r in data["open"]}, 0, 0, set()
        for item, act, *_ in json.loads(Path(a.check).read_text()):
            if item not in rows or act not in minutes:
                raise SystemExit(f"--check: unknown item or action: {item} / {act}")
            who = rows[item][a.per] if a.per else item
            if used + minutes[act] <= left and who not in done:
                done.add(who)
                used += minutes[act]
                got += add(rows[item], act)
        print(f"\nThe chosen week uses {used} of {left} minutes and is expected to add {got:g} of a possible {worth:g}" + (f": {got / worth:.0%}." if worth else "."))
        print("The build still earns." if not worth or got >= 0.8 * worth else "The build LOSES THE MONEY: what earns is not where the person looks. Fix that before anything else.")


if __name__ == "__main__":
    main()
