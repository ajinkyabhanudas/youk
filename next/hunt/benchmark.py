"""A frozen, held-out benchmark a mechanism change must pass before it is adopted.

  benchmark.py build --repo R --train-before DAY --test-until DAY   freeze the held-out labels
  benchmark.py run --current-min-esc 3 --proposed-min-esc 2          verdict: adopt or reject

measure proposes changes to how hunt learns the team's bar. This scores such a change the only
honest way: on data the change never saw. `build` freezes, from the team's own history, which
classes they escalated in a held-out window AFTER a training cutoff. `run` then trains the current
bar and the proposed bar on the history strictly BEFORE that cutoff and scores each against the
frozen future:
  - recall: of the classes the team went on to escalate, how many did the bar foresee,
  - precision: of the classes the bar predicted, how many the team ever escalated at all.
A change is adopted only if it raises recall without lowering precision.

The training cutoff is fixed by the frozen split, so `run` cannot train a variant into its own test
window (that would leak the answer); to test the effect of more training history you rebuild the
benchmark with an earlier cutoff, a visible act. The benchmark only reads history: it changes no
mechanism, and never the proof gate. It reuses hunt.learn_bar directly, so it cannot drift from the
bar it is meant to judge.

Today it scores the bar, the one mechanism that is a deterministic function of history. The finder
and the ranker need agent runs and judge answers to score, and are not benchmarked here yet.
"""
import argparse
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "proof"))
import proof  # noqa: E402
sys.path.insert(0, str(HERE))
import hunt  # noqa: E402

PROOF_GATE = "frozen: this tool scores the bar and proposes nothing about the fails-twice gate, the drift filter, or the tier definition"
# The canonical definitions of "a fix" and "an escalation". Ground truth uses these, never a
# variant's own regexes, so what counts as the right answer never changes with the thing being judged.
CANON_FIXES = r"fix|hotfix|\[security\]|resolve|correct|prevent|harden"
CANON_MARKS = r"\[security\]|\bcve-|ghsa|hotfix|out.?of.?band"


def profile(repo, before, fixes, marks):
    """Raw per-class [fixes, escalations] counts over history until `before`, via the real bar."""
    return hunt.learn_bar(repo, before, fixes, marks, 1)["profile"]


def build(a):
    box = proof.Box(a.dir)
    full = profile(a.repo, a.test_until, a.fixes, a.marks)    # escalations up to the end of the test window
    train = profile(a.repo, a.train_before, a.fixes, a.marks)  # escalations up to the training cutoff
    classes = set(full) | set(train)
    in_test = {c: full.get(c, [0, 0])[1] - train.get(c, [0, 0])[1] for c in classes}
    cases = {
        "repo": a.repo, "train_before": a.train_before, "test_until": a.test_until,
        "fixes": a.fixes, "marks": a.marks, "min_count": a.min_count,
        "escalated_in_test": sorted(c for c, n in in_test.items() if n >= a.min_count),
        "escalated_ever": sorted(c for c, v in full.items() if v[1] >= 1),
    }
    box.put("benchmark", cases)
    print(f"Froze the held-out benchmark for {a.repo}")
    print(f"  train on history before {a.train_before}; test on escalations in ({a.train_before}, {a.test_until}]")
    print(f"  the team escalated in the held-out window: {', '.join(cases['escalated_in_test']) or '(none)'}")
    print(f"  escalated ever (for precision): {', '.join(cases['escalated_ever']) or '(none)'}")
    return 0


def evaluate(cases, predicted):
    test, ever, pred = set(cases["escalated_in_test"]), set(cases["escalated_ever"]), set(predicted)
    recall = round(len(pred & test) / len(test), 3) if test else None
    precision = round(len(pred & ever) / len(pred), 3) if pred else 1.0
    return {"predicted": sorted(pred), "recall": recall, "precision": precision}


def run(a):
    box = proof.Box(a.dir)
    cases = box.get("benchmark")
    repo, before = cases["repo"], cases["train_before"]   # cutoff is fixed by the frozen split; no variant moves it
    cur = hunt.learn_bar(repo, before, a.current_fixes, a.current_marks, a.current_min_esc)["escalated"]
    prop = hunt.learn_bar(repo, before, a.proposed_fixes, a.proposed_marks, a.proposed_min_esc)["escalated"]
    mc, mp = evaluate(cases, cur), evaluate(cases, prop)

    if mc["recall"] is None:
        verdict, why = "reject", "the frozen window holds no team escalation to score against; rebuild the benchmark over a window that does"
    elif mp["recall"] > mc["recall"] and mp["precision"] >= mc["precision"]:
        verdict, why = "adopt", f"recall {mc['recall']} -> {mp['recall']} with precision held at {mp['precision']}"
    elif mp["recall"] <= mc["recall"]:
        verdict, why = "reject", f"recall did not improve ({mc['recall']} -> {mp['recall']})"
    else:
        verdict, why = "reject", f"recall rose to {mp['recall']} but precision regressed ({mc['precision']} -> {mp['precision']})"

    out = {"repo": repo, "frozen_on": cases["test_until"], "train_before": before,
           "current": mc, "proposed": mp, "verdict": verdict, "why": why,
           "touches_proof_gate": False, "proof_gate": PROOF_GATE}
    box.put("benchmark-run", out)
    print(f"Benchmark on {repo} (frozen on the window ending {cases['test_until']})")
    print(f"  current : predicted {mc['predicted'] or '(none)'}  recall {mc['recall']}  precision {mc['precision']}")
    print(f"  proposed: predicted {mp['predicted'] or '(none)'}  recall {mp['recall']}  precision {mp['precision']}")
    print(f"  VERDICT: {verdict.upper()} ({why})")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    b = sub.add_parser("build", help="freeze the held-out labels from the team's history")
    b.add_argument("--dir", default="hunt")
    b.add_argument("--repo", required=True)
    b.add_argument("--train-before", dest="train_before", required=True, help="the training cutoff (YYYY-MM-DD); nothing on or after it is trained on")
    b.add_argument("--test-until", dest="test_until", required=True, help="the end of the held-out window (YYYY-MM-DD)")
    b.add_argument("--fixes", default=CANON_FIXES, help="canonical definition of a bug fix for the ground truth")
    b.add_argument("--marks", default=CANON_MARKS, help="canonical definition of an escalation for the ground truth")
    b.add_argument("--min-count", dest="min_count", type=int, default=1, help="escalations of a class in the held-out window before it counts as ground truth")
    b.set_defaults(func=build)

    r = sub.add_parser("run", help="score the current and proposed bar against the frozen labels")
    r.add_argument("--dir", default="hunt")
    r.add_argument("--current-min-esc", dest="current_min_esc", type=int, default=3)
    r.add_argument("--current-fixes", dest="current_fixes", default=CANON_FIXES)
    r.add_argument("--current-marks", dest="current_marks", default=CANON_MARKS)
    r.add_argument("--proposed-min-esc", dest="proposed_min_esc", type=int, default=3)
    r.add_argument("--proposed-fixes", dest="proposed_fixes", default=CANON_FIXES)
    r.add_argument("--proposed-marks", dest="proposed_marks", default=CANON_MARKS)
    r.set_defaults(func=run)

    a = p.parse_args(argv)
    return a.func(a)


if __name__ == "__main__":
    sys.exit(main())
