"""python3 score.py: recompute every field test result from the published marks. Test 3 is in build/results.txt."""
import json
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
