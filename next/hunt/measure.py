"""Measure hunt against the one oracle it has: what the team itself fixed after we looked.

  measure.py --dir hunt [--ref HEAD]

hunt keeps, in its own book, which faults it surfaced and which the team later put right
(`again` bisects each to the fixing commit). This reads that book and the repository and scores
hunt against the team's own subsequent fixes, the only ground truth that is external and
falsifiable:
  - faults we surfaced that the team then fixed  -> we were right,
  - fixes the team made in code we swept but never flagged  -> we missed.
It attributes each miss to one stage of the pipeline, reports where hunt is drifting from the
team's behaviour, and writes a queue of bounded, human-approved changes.

It changes nothing. It proposes changes only to how hunt FINDS and RANKS, never to how it PROVES.
The fails-twice gate, the drift filter and the tier definition are frozen and hand-governed; a
proof-robustness signal is routed to a human, never turned into an automatic change.
"""
import argparse
import collections
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "proof"))
import proof  # noqa: E402
sys.path.insert(0, str(HERE))
import hunt  # noqa: E402

# The one invariant that keeps a self-measuring tool safe: it may move the finder and the ranker,
# never the proof. Stated in the report so a reader, and any later loop, is held to it.
PROOF_GATE = "frozen: this tool proposes no change to the fails-twice gate, the drift filter, or the tier definition"


def sha_at(repo, ref):
    return proof.git(repo, "rev-parse", "--verify", ref + "^{commit}").strip()


def commit_day(repo, sha):
    return proof.git(repo, "show", "-s", "--format=%cs", sha).strip()


def newest_base(repo, bases):
    """The most recent commit hunt looked at. Recall counts only fixes strictly after it, so a fix
    the team made before we ever swept is never held against us."""
    return max(bases, key=lambda b: commit_day(repo, b)) if bases else None


def team_fixes(repo, cutoff, now, fixes_rx):
    """The team's own bug fixes between the cutoff and now, each with the source files it changed."""
    rows = proof.git(repo, "log", "--first-parent", "--no-merges", f"{cutoff}..{now}", "--format=%H%x09%cs%x09%s").splitlines()
    out = []
    for row in rows:
        sha, day, title = row.split("\t", 2)
        if not fixes_rx.search(title):
            continue
        files = [p for kind, p in proof.touched(repo, sha) if kind != "D" and p.endswith(proof.SOURCE) and not proof.TEST.search(p)]
        if files:
            out.append({"sha": sha, "day": day, "title": title, "files": files})
    return out


def proposals(breadth, depth, under, stale, bar):
    """Bounded changes to one mechanism each, every one for a human to approve and benchmark. None
    touches the proof gate; the robustness signal is a flag to a person, not a change to propose."""
    out = []
    if breadth:
        out.append({"mechanism": "finder-coverage", "apply": "human", "touches_proof_gate": False,
                    "signal": f"{len(breadth)} team fix(es) in code no hunt started near",
                    "change": "add starting points in those areas, or raise --starts / --look-back",
                    "evidence": [fx["sha"][:10] for fx in breadth[:8]]})
    if depth:
        out.append({"mechanism": "finder-strategy", "apply": "human", "touches_proof_gate": False,
                    "signal": f"{len(depth)} team fix(es) in files a hunt started from but flagged nothing",
                    "change": "strengthen the hunter prompt or add a pass; prove it on held-out fixes before adopting",
                    "evidence": [fx["sha"][:10] for fx in depth[:8]]})
    if under:
        out.append({"mechanism": "bar", "apply": "human", "touches_proof_gate": False,
                    "signal": f"classes the team escalated after the cutoff that the bar did not learn: {', '.join(under)}",
                    "change": f"widen the bar's training window past {bar.get('before')} or lower --min-esc",
                    "evidence": under})
    if stale:
        out.append({"mechanism": "proof-robustness", "apply": "human-only", "touches_proof_gate": False,
                    "signal": f"{len(stale)} proof(s) went stale (the code moved under the test)",
                    "change": "REVIEW BY HAND. The fails-twice gate and drift filter are not auto-tuned; this is a flag, not a change.",
                    "evidence": [f["id"] for f in stale[:8]]})
    return out


def score(a):
    box = proof.Box(a.dir)
    book = box.get("book")
    bar = box.get("bar", {})
    repo = book["repo"]
    now = sha_at(repo, a.ref or book["ref"])
    found = book["found"]
    confirmed = [f for f in found if f.get("gone")]
    stale = [f for f in found if f.get("stale") and not f.get("gone")]
    bases = sorted({f["base"] for f in found} | {s["base"] for s in book.get("starts", [])})
    cutoff = newest_base(repo, bases)

    fixes_rx, marks_rx = re.compile(a.fixes, re.I), re.compile(a.marks, re.I)
    found_files = {f["path"] for f in found if not f.get("stale")}
    start_files = {p for s in book.get("starts", []) for p in s.get("files", [])}
    gone_commits = {f["gone"]["commit"] for f in confirmed}

    fixes = team_fixes(repo, cutoff, now, fixes_rx) if cutoff and cutoff != now else []
    covered, missed = [], []
    for fx in fixes:
        (covered if (fx["sha"] in gone_commits or set(fx["files"]) & found_files) else missed).append(fx)
    # Attribute each miss to one stage: did a hunt start in those files at all?
    breadth = [fx for fx in missed if not set(fx["files"]) & start_files]   # finder never looked there
    depth = [fx for fx in missed if set(fx["files"]) & start_files]         # finder looked, found nothing

    # Calibration: classes the team escalated AFTER the cutoff that the bar, trained before it, did
    # not learn. The future is the held-out test of the bar.
    bar_esc = set(bar.get("escalated", []))
    post_esc = collections.Counter()
    for fx in fixes:
        if marks_rx.search(fx["title"]):
            for c in hunt.categorize(fx["title"]) or ["security"]:
                post_esc[c] += 1
    under = sorted(c for c, n in post_esc.items() if n >= a.min_signal and c not in bar_esc) if bar else []

    total = len(found)
    report = {
        "repo": repo, "proof_gate": PROOF_GATE,
        "cutoff": cutoff, "cutoff_day": commit_day(repo, cutoff) if cutoff else None, "now": now,
        "surfaced": total,
        "confirmed_by_team_fix": [{"id": f["id"], "path": f["path"], "fix": f["gone"]["commit"][:10], "day": f["gone"]["day"]} for f in confirmed],
        "stale": [{"id": f["id"], "path": f["path"]} for f in stale],
        "stale_rate": round(len(stale) / total, 3) if total else 0.0,
        "recall_window_fixes": len(fixes),
        "covered": len(covered),
        "missed": [{"sha": fx["sha"][:10], "day": fx["day"], "title": fx["title"][:120], "files": fx["files"][:6]} for fx in missed],
        "missed_breadth": len(breadth), "missed_depth": len(depth),
        "recall_proxy": round(len(covered) / (len(covered) + len(missed)), 3) if (covered or missed) else None,
        "calibration_under": under,
        "proposals": proposals(breadth, depth, under, stale, bar),
    }
    box.put("measure", report)
    summarize(report)
    return 0


def summarize(r):
    print(f"Scored hunt on {r['repo']}")
    print(f"  {(r['cutoff'] or '?')[:10]} ({r['cutoff_day']}) .. now {r['now'][:10]}")
    print(f"  surfaced {r['surfaced']}: the team later fixed {len(r['confirmed_by_team_fix'])} of them (we were right), {len(r['stale'])} went stale")
    if r["recall_proxy"] is None:
        print("  recall: no post-cutoff fix history yet to score against")
    else:
        print(f"  recall proxy {r['recall_proxy']:.0%}: of {r['recall_window_fixes']} team fixes since the cutoff, {r['covered']} in code we flagged, "
              f"{len(r['missed'])} missed ({r['missed_breadth']} never started near, {r['missed_depth']} started near but missed)")
    if r["calibration_under"]:
        print(f"  calibration: the bar missed classes escalated since the cutoff: {', '.join(r['calibration_under'])}")
    print(f"  proposals: {len(r['proposals'])}, all for a human to approve. Proof gate {r['proof_gate'].split(':')[0]}.")
    for p in r["proposals"]:
        print(f"    - [{p['mechanism']}] {p['signal']}")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dir", default="hunt", help="the hunt folder with book.json (and bar.json, if a bar was learned)")
    p.add_argument("--ref", help="the code to score against as 'now' (default: the ref start used)")
    p.add_argument("--fixes", default=r"fix|hotfix|\[security\]|resolve|correct|prevent|harden", help="what marks a commit as a bug fix")
    p.add_argument("--marks", default=r"\[security\]|\bcve-|ghsa|hotfix|out.?of.?band", help="what marks a fix the team escalated")
    p.add_argument("--min-signal", dest="min_signal", type=int, default=2, help="post-cutoff escalations of a class before it counts as a calibration gap")
    return score(p.parse_args(argv))


if __name__ == "__main__":
    sys.exit(main())
