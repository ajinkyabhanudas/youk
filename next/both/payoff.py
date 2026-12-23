"""Find what has actually paid off in an owner's past records, and the best use of this week. Needs only Python. Sends nothing anywhere.

python3 payoff.py records.json [--done done] [--result result] [--nothing nothing] [--plan plan.json] [--check week.json] [--per field]

records.json: {"past": [rows with what was done and what came of it], "open": [rows], "actions": [{"name", "minutes"}], "minutes_per_week": N}. Only "past" is required.
--plan writes the best week: [["item id", "action", expected gain], ...], best first.
--check scores a week somebody chose ([["item id", "action"], ...]) against the best one: run it after every change to a build, to see whether the build still earns.
--per is for when several open items belong to one person: at most one action each.
It does not bet on one explanation. It tries every way to split the records by one or two fields, weighs each by how well it explains what happened, starts from the assumption that most actions do nothing, and adds up the weighted gains.
It shows what went with better results, not proof of cause: if people only called customers who were about to pay, calling will look better than it is."""
import argparse
import itertools
import json
import math
from collections import defaultdict
from pathlib import Path

IDLE = 0.6  # before looking: the chance that an action changes nothing for a group
PRIOR = (0.2, 0.3, 0.5)  # before looking: no field matters, one does, two together do
DOUBT = 0.6  # evidence counts for this much, since real records are never as tidy as the arithmetic assumes
SMALL = 0.5  # a week worth less than this, measured against how much results vary anyway, is called weak: 3 in 4 patternless records fall under it


def number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def side(split, row):
    """Which group of a split a row falls in."""
    field, how, at = split
    v = row.get(field)
    if how == "each":
        return str(v)
    return v is not None and (v >= at if how == "from" else str(v) == at)


def splits(rows, field):
    """The ways to divide the rows by one field: numbers at a few cut points, words one against the rest or each apart."""
    known = [r[field] for r in rows if r.get(field) is not None]
    if len(set(map(str, known))) < 2:
        return []
    apart, few = [], max(8, 0.08 * len(rows))
    if all(map(number, known)):
        kinds, s = sorted(set(known)), sorted(known)
        cuts = kinds[1:] if len(kinds) <= 8 else sorted({s[len(s) * i // 8] for i in range(1, 8)} - {kinds[0]})
        found = [(field, "from", c) for c in cuts]
    else:
        kinds = sorted(set(map(str, known)))
        if len(kinds) > 12:
            return []
        found = [(field, "is", c) for c in kinds] if len(kinds) > 2 else []
        apart = [(field, "each", "")] if len(kinds) <= 6 else []
    if len(kinds) == 2 and apart and min(sum(str(v) == k for v in known) for k in kinds) < few:
        return []
    return apart + [x for x in found if few <= sum(side(x, r) for r in rows) <= len(rows) - few]


def add_logs(x):
    m = max(x)
    return m + math.log(sum(math.exp(v - m) for v in x))


def group(stats, levels, noise, wide, nothing):
    """One group of rows: how well "each action does nothing or something" explains it, and the expected effect of each action there."""
    logs, effects = [], []
    for level, log in levels:
        effect = {}
        for action, n, total, squares in stats:
            idle = -n / 2 * math.log(2 * math.pi * noise) - (squares - 2 * level * total + n * level * level) / 2 / noise
            if action == nothing:
                log += idle
                continue
            v = 1 / (n / noise + 1 / wide)
            shift = (total - n * level) / noise * v
            a, b = math.log(IDLE) + idle, math.log(1 - IDLE) + idle + 0.5 * math.log(v / wide) + shift * shift / 2 / v
            both = add_logs([a, b])
            log += both
            effect[action] = math.exp(b - both) * shift
        logs.append(log)
        effects.append(effect)
    whole = add_logs(logs)
    weights = [math.exp(x - whole) for x in logs]
    return whole, {k: sum(w * e[k] for w, e in zip(weights, effects)) for k in effects[0]}


def explain(past, fields, done, result, nothing, scale):
    """Every explanation with its log weight and the effect of each action in each of its groups."""
    y = [float(r[result]) / (float(r[scale]) if scale else 1) for r in past]
    mean = sum(y) / len(y)
    wide = sum((v - mean) ** 2 for v in y) / len(y) or 1.0
    single = [s for f in fields for s in splits(past, f)]
    share = {f: sum(s[0] == f for s in single) for f in fields}
    pairs = [(a, b) for a, b in itertools.combinations(single, 2) if a[0] != b[0]]
    of = {h: 1 / math.prod(share[s[0]] for s in h) for h in [(s,) for s in single] + pairs}
    sums = [1, sum(of[(s,)] for s in single), sum(of[p] for p in pairs)]
    ways = [((), math.log(PRIOR[0]))] + [(h, math.log(PRIOR[len(h)] * p / sums[len(h)])) for h, p in of.items()]
    where = {s: [side(s, r) for r in past] for s in single}
    levels = [(mean + wide ** 0.5 * (0.3 * k - 2.4), -((0.3 * k - 2.4) ** 2) / 2) for k in range(17)]
    norm = add_logs([p for _, p in levels])
    levels = [(g, p - norm) for g, p in levels]
    tables = {}
    for h, _ in ways:
        cells = defaultdict(lambda: [0, 0.0, 0.0])
        for i, v in enumerate(y):
            c = cells[tuple(where[s][i] for s in h), past[i][done]]
            c[0] += 1
            c[1] += v
            c[2] += v * v
        tables[h] = cells
    noise, out = 0.81 * wide, []
    for _ in range(2):
        out, seen = [], {}
        for h, log in ways:
            effect = {}
            for g in {k[0] for k in tables[h]}:
                stats = tuple((k[1], c[0], round(c[1], 9), round(c[2], 9)) for k, c in sorted(tables[h].items(), key=str) if k[0] == g)
                if stats not in seen:
                    seen[stats] = group(stats, levels, noise, wide, nothing)
                log += DOUBT * seen[stats][0]
                effect[g] = seen[stats][1]
            out.append((log, h, effect))
        cells = tables[max(out, key=lambda t: t[0])[1]]
        noise = max(wide / 16, sum(c[2] - c[1] ** 2 / c[0] for c in cells.values()) / max(1, len(y) - len(cells)))
    return out


def learn(past, fields, a):
    """(what the result is in proportion to, or None; the explanations as (weight, splits, effects), likeliest first)"""
    sizes = {}
    for f in fields:
        known = [r[f] for r in past if number(r.get(f)) and r[f] > 0]
        if len(known) >= 0.9 * len(past) and len(set(known)) > 1:
            sizes[f] = [r for r in past if number(r.get(f)) and r[f] > 0]
    paid = [f for f, rows in sizes.items() if sum(r[a.result] in (0, r[f]) for r in rows) >= 0.97 * len(rows)]
    tries = []
    for scale in paid[:1] or [None] + [f for f, rows in sizes.items() if len(rows) == len(past) and len({r[f] for r in rows}) > 8]:
        ways = explain(sizes[scale] if scale else past, fields, a.done, a.result, a.nothing, scale)
        tries.append((add_logs([w[0] for w in ways]) - (DOUBT * sum(math.log(r[scale]) for r in sizes[scale]) if scale else 0), scale, ways))
    _, scale, ways = max(tries, key=lambda t: t[0])
    whole = add_logs([w[0] for w in ways])
    return scale, sorted(((math.exp(w - whole), h, e) for w, h, e in ways), key=lambda t: -t[0])


def gains(row, scale, ways, usual=1):
    out = defaultdict(float)
    size = float(row[scale]) if scale and number(row.get(scale)) else usual  # an unknown amount counts as a usual one
    for weight, h, effect in ways:
        if weight < 1e-5:
            break
        for action, e in effect.get(tuple(side(s, row) for s in h), {}).items():
            out[action] += weight * e * size
    return out


def best_week(people, gain, minutes, left):
    top = [(0.0, ())] * (left + 1)
    for rows in people.values():
        new = top[:]
        for r, (act, m) in itertools.product(rows, minutes.items()):
            g = gain[r["id"]].get(act, 0)
            for t in range(m, left + 1) if g > 0 else ():
                if top[t - m][0] + g > new[t][0]:
                    new[t] = (top[t - m][0] + g, top[t - m][1] + ((r["id"], act, round(g, 2)),))
        top = new
    return sorted(top[-1][1], key=lambda x: -x[2] / minutes[x[1]])


def named(split, at):
    field, how, cut = split
    return f"{field} {at}" if how == "each" else f"{field} {'' if at else 'under '}{cut}{' or more' if at else ''}" if how == "from" else f"{field} {'' if at else 'not '}{cut}"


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
    if not any(r[a.done] == a.nothing for r in past):
        raise SystemExit(f'no past row where nothing was done ("{a.nothing}"), so no way to tell what an action added. Add the rows that were left alone, or name them with --nothing.')
    todo = data.get("open") or []
    known = {k for r in todo or past for k in r}
    fields = [f for f in past[0] if f in known and f not in (a.done, a.result, "id", "week")]
    scale, ways = learn(past, fields, a)
    amounts = sorted(r[scale] for r in past if number(r.get(scale))) if scale else [1]
    usual = amounts[len(amounts) // 2]
    minutes = {x["name"]: x["minutes"] for x in data.get("actions", [])} or {d: 1 for d in sorted({r[a.done] for r in past}) if d != a.nothing}
    weights = defaultdict(float)
    for w, h, _ in ways:
        for f in {s[0] for s in h}:
            weights[f] += w
    print(f"{len(past)} past rows{f'; the result goes in proportion to {scale}' if scale else ''}. How sure it is that a field matters to the result:")
    print("  " + ", ".join(f"{f} {w:.0%}" for f, w in sorted(weights.items(), key=lambda x: -x[1])[:5] if w >= 0.05))
    top, groups = ways[0][1], defaultdict(list)
    for r in past:
        groups[tuple(side(s, r) for s in top)].append(r)
    print(f"\nWhat each action adds over doing nothing, on average{' for one item' if not scale else ''}, by the likeliest split (times tried):")
    for g, rows in sorted(groups.items(), key=str):
        each = [gains(r, scale, ways, usual) for r in rows]
        print(f"  {' and '.join(map(named, top, g)) or 'all'} | " + " | ".join(f"{act}: {sum(e[act] for e in each) / len(each):+.2f} ({sum(r[a.done] == act for r in rows)})" for act in minutes) + f" | nothing ({sum(r[a.done] == a.nothing for r in rows)})")
    if not todo:
        return
    gain = {r["id"]: gains(r, scale, ways, usual) for r in todo}
    people = defaultdict(list)
    for r in todo:
        people[r[a.per] if a.per else r["id"]].append(r)
    left = data.get("minutes_per_week", sum(minutes.values()) * len(todo))
    plan = best_week(people, gain, minutes, left)
    worth = sum(x[2] for x in plan)
    results = [float(r[a.result]) for r in past]
    average = sum(results) / len(results)
    weak = worth <= SMALL * (sum((y - average) ** 2 for y in results) / len(results) * max(1, len(plan))) ** 0.5
    if weak:
        print("\nWEAK: the records hint at most; this could be chance. Tell the owner so, offer the week below only as something to try, and make the build record what comes of it.")
    if a.plan:
        Path(a.plan).write_text(json.dumps([list(x) for x in plan]))
        print(f"\nBest use of {left} minutes on the {len(todo)} open items: {len(plan)} actions, expected to add {worth:.4g}. Written to {a.plan}.")
    if a.check:
        rows, got, used, done = {r["id"]: r for r in todo}, 0, 0, set()
        for item, act, *_ in json.loads(Path(a.check).read_text()):
            if item not in rows or act not in minutes:
                raise SystemExit(f"--check: unknown item or action: {item} / {act}")
            who = rows[item][a.per] if a.per else item
            if used + minutes[act] <= left and who not in done:
                done.add(who)
                used += minutes[act]
                got += gain[item].get(act, 0)
        if weak:
            print(f"\nThe records are too weak to say whether this build earns (it uses {used} of {left} minutes).")
            return
        print(f"\nThe chosen week uses {used} of {left} minutes and is expected to add {got:.4g} of a possible {worth:.4g}: {got / worth:.0%}.")
        print("The build still earns." if got >= 0.8 * worth else "The build LOSES THE MONEY: what earns is not where the person looks. Fix that before anything else.")


if __name__ == "__main__":
    main()
