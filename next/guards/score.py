"""Were the alarms right? Reads what replay wrote.  python3 score.py REPO alarms.jsonl UNTIL reading.json key.json [guards folder]

For every alarm: did a later change take the flagged line out again? The same is asked of random lines added to the same files by the same changes.
Also writes a blind reading: alarms and decoys mixed, with the lesson, for a reader who does not know which is which.
"""
import collections
import json
import random
import sys
from pathlib import Path

import guards as g

repo, alarms, until, reading, key = sys.argv[1:6]
hits = [json.loads(line) for line in open(alarms)]
since = min(h["day"] for h in hits)
commits, blob, r = g.changes(repo, since, until), g.Blobs(repo), random.Random(21)
place = {c[0]: i for i, c in enumerate(commits)}
touched = collections.defaultdict(list)
for i, (_, _, title, files) in enumerate(commits):
    for path, old, new in files:
        touched[path].append((i, title, old, new))


def count(sha, text):
    return sum(line.strip() == text for line in blob(sha).split("\n")) if sha else 0


def gone(h):
    """The first later change that leaves fewer of these lines in the file."""
    for i, title, old, new in touched[h["path"]]:
        if i > place[h["commit"]] and count(new, h["text"]) < count(old, h["text"]):
            return {"by": commits[i][0], "title": title}
    return None


def new_lines(h):
    old, new = next((o, n) for i, _, o, n in touched[h["path"]] if i == place[h["commit"]])
    before = collections.Counter(line.strip() for line in blob(old).split("\n"))
    return [(n, line.strip()) for n, line in enumerate(blob(new).split("\n"), 1) if len(line.strip()) > 8 and not before[line.strip()] and line.strip() != h["text"]]


for h in hits:
    h["gone"] = gone(h)
control = []
for h in hits:
    lines = new_lines(h)
    for n, text in r.sample(lines, min(5, len(lines))):
        control.append(bool(gone({**h, "text": text})))
taken = sum(bool(h["gone"]) for h in hits)
fixed = sum(bool(h["gone"]) and h["gone"]["title"].lower().startswith(("fix", "revert", "hotfix")) for h in hits)
print(f"{len(hits)} alarms from {len({h['guard'] for h in hits})} guards in {len(commits)} changes: {1000 * len(hits) / len(commits):.1f} per 1,000")
print(f"taken out later: {taken} of {len(hits)} ({taken / len(hits):.0%}), {fixed} of them by a fix; random lines beside them: {sum(control)} of {len(control)} ({sum(control) / max(1, len(control)):.0%})")
for name, n in collections.Counter(h["guard"] for h in hits).most_common():
    print(f"  {n:4} {name}  taken out {sum(bool(h['gone']) for h in hits if h['guard'] == name)}")

folder = Path(sys.argv[6]) if len(sys.argv) > 6 else Path("guards")
lesson = {p.stem: g.Guard(p) for p in folder.glob("*.py")}
some = hits if len(hits) <= 80 else r.sample(hits, 80)
rows = [(h, True, h["line"]) for h in some]
for h in some:   # a decoy is a line of the same change that holds what the guard looks near, or else any new line; the guard was silent on it
    lines = [x for x in new_lines(h)]
    near = [x for x in lines if any(n in x[1] for n in lesson[h["guard"]].needs)] or lines
    if near:
        rows.append((h, False, r.choice(near)[0]))
r.shuffle(rows)
ask, answers = [], {}
for i, (h, real, n) in enumerate(rows):
    new = next(nw for j, _, _, nw in touched[h["path"]] if j == place[h["commit"]])
    text = blob(new).split("\n")
    ask.append({"id": i, "lesson": lesson[h["guard"]].why, "path": h["path"], "line": n, "code": "\n".join(f"{'>>' if k == n else '  '}{k}: {text[k - 1]}" for k in range(max(1, n - 25), min(len(text), n + 25) + 1))})
    answers[i] = {"guard": h["guard"], "real": real, "commit": h["commit"], "path": h["path"], "gone": h["gone"] if real else None}
json.dump(ask, open(reading, "w"), indent=1)
json.dump(answers, open(key, "w"), indent=1)
