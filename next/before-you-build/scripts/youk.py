#!/usr/bin/env python3
"""youk's memory of its own advice: what it told you to build, and whether that held.

Standard library only, no network, no model. Git decides the results, not the model that gave the
advice. Nothing stored here is ever run as a command.

    youk.py init                      add two lines to AGENTS.md or CLAUDE.md so agents use youk
    youk.py look "feature"            settle what git can settle, then show what matters here
    youk.py add --feature F --call C --pattern P --kind data --has TEXT [--declined] [--basis known]
    youk.py settle ID held|reworked|open --why "..."
    youk.py teach "when ..., ..."     save a lesson you already know, for all your projects
    youk.py forget "when ..., ..."    remove a lesson everywhere
    youk.py score                     how often the advice was right

A call is followed by a piece of text (`--has`), such as a table or field name:
  accepted: held once the text has been in the code for 14 days and its file changed 5 more times;
            reworked if it was there and is gone
  declined: returned if the text turns up later anyway, so the advice was right
Anything else stays open. No news is never counted as success.

Calls live in .youk/calls.jsonl in the project. Only the general pattern and its result go to your
own file outside the project, so one project's details never show up in another.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

HOLD_DAYS, HOLD_CHANGES = 14, 5     # an accepted call has held after both
QUIET_AFTER, QUIET_BELOW = 4, 0.5   # a kind of advice goes quiet after this many results, under this share right
DROP_AFTER = 2                      # a pattern reworked this often, and never right, is dropped
SHOW = 40                           # lessons listed; the model picks, since word overlap cannot see an equivalent
KINDS = ("data", "scope", "order", "interface", "measure")
RIGHT, WRONG = ("held", "returned"), ("reworked",)
FENCE = ("<!-- youk:start -->", "<!-- youk:end -->")
BLOCK = f"""{FENCE[0]}
Before writing code for a new feature, follow the `before-you-build` skill, without being asked.
Skip it for bug fixes, refactors and small edits.
{FENCE[1]}
"""


def die(message: str) -> None:
    print(f"youk: {message}", file=sys.stderr)
    raise SystemExit(2)


def git(root: Path, *args: str) -> tuple[int, str]:
    done = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, errors="replace")
    return done.returncode, done.stdout.strip()


def project_root() -> Path:
    code, top = git(Path.cwd(), "rev-parse", "--show-toplevel")
    if code:
        die("this folder is not a git repository, so calls cannot be checked later")
    return Path(top)


def shared_file() -> Path:
    if os.environ.get("YOUK_PATTERNS"):
        return Path(os.environ["YOUK_PATTERNS"])
    base = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
    return Path(base) / "youk" / "patterns.jsonl"


def load(path: Path) -> list[dict]:
    if not path.exists():
        return []
    rows = []
    for n, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            try:
                rows.append(json.loads(line))
            except json.JSONDecodeError:
                die(f"{path} line {n} is not valid JSON; fix or remove it, nothing was changed")
    return rows


def save(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        fh.writelines(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    os.replace(tmp, path)


def calls_file(root: Path) -> Path:
    return root / ".youk" / "calls.jsonl"


def share(rows: list[dict]) -> None:
    """Copy pattern, kind and result to the owner's own file. Never the feature, call or project."""
    path = shared_file()
    known = {r["id"]: r for r in load(path)}
    for r in rows:
        known[r["id"]] = {k: r.get(k) for k in ("id", "pattern", "kind", "basis", "decision", "result", "model", "date")}
    save(path, list(known.values()))


def find(root: Path, text: str) -> str | None:
    """The first committed code file holding this exact text. Notes and youk's own file do not count."""
    code, out = git(root, "grep", "-l", "-F", "-e", text, "HEAD", "--", ".", ":!.youk", ":!*.md", ":!*.txt")
    return out.splitlines()[0].split(":", 1)[1] if code == 0 and out else None


def advance(root: Path, call: dict, today: date) -> bool:
    """Move one call on by what git shows. A result set by a person stays."""
    if call.get("by") == "person" or call["result"] in ("reworked", "returned"):
        return False
    before = dict(call)
    where = find(root, call["has"])
    head = git(root, "rev-parse", "HEAD")[1]
    # Another branch, or a squash merge: the commit we saw it in is not part of this history.
    same_line = bool(call.get("seen")) and git(root, "merge-base", "--is-ancestor", call["seen"], "HEAD")[0] == 0
    if call["decision"] == "declined":
        if where:
            call.update(result="returned", evidence=f"you declined it, and it is now in {where}")
    elif where:
        if not same_line:
            call.update(seen=head, seen_on=call.get("seen_on") or today.isoformat())
        call["file"] = where
        changes = git(root, "rev-list", "--count", f"{call['seen']}..HEAD", "--", where)[1]
        days = (today - date.fromisoformat(call["seen_on"])).days
        if call["result"] == "open" and changes.isdigit() and int(changes) >= HOLD_CHANGES and days >= HOLD_DAYS:
            call.update(result="held", evidence=f"still in {where} after {days} days and {changes} later changes to it")
    elif same_line:
        call.update(result="reworked", evidence=f"was in {call.get('file')}, now gone")
    return call != before


def tally(rows: list[dict]) -> tuple[int, int]:
    return sum(r["result"] in RIGHT for r in rows), sum(r["result"] in WRONG for r in rows)


def quiet_kinds(rows: list[dict]) -> list[str]:
    out = []
    for kind in KINDS:
        right, wrong = tally([r for r in rows if r["kind"] == kind])
        if right + wrong >= QUIET_AFTER and right / (right + wrong) < QUIET_BELOW:
            out.append(kind)
    return out


def words(text: str) -> set[str]:
    return {w[:6] for w in re.findall(r"[a-z]{4,}", text.lower())}


def cmd_look(args: argparse.Namespace) -> None:
    root, today = project_root(), date.today()
    rows = load(calls_file(root))
    moved = [r for r in rows if advance(root, r, today)]
    if moved:
        save(calls_file(root), rows)
        share(rows)
    for r in moved:
        if r["result"] != "open":
            print(f"RESULT {r['id']} {r['result']}: {r['call']} ({r['evidence']})")
    everyone = load(shared_file())
    if quiet_kinds(everyone):
        print("GO QUIET on " + ", ".join(quiet_kinds(everyone)) + ": past advice there was mostly wrong. Only say it if known, not guessed.")
    groups = defaultdict(list)
    for r in everyone:
        groups[r["pattern"].strip().lower()].append(r)
    want, lessons = words(args.feature), []
    for group in groups.values():
        right, wrong = tally(group)
        if wrong >= DROP_AFTER and not right:
            print(f"DO NOT REPEAT: {group[0]['pattern']} (reworked {wrong} times)")
        elif right or any(r["result"] == "taught" for r in group):
            lessons.append((len(want & words(group[0]["pattern"])), right - wrong, group[0]["pattern"], right, wrong))
    if lessons:
        print("LESSONS from all your projects. Most will not apply. Use at most three, only where the same situation "
              "exists here:")
    for _, _, pattern, right, wrong in sorted(lessons, key=lambda x: x[:2], reverse=True)[:SHOW]:
        print(f"- {pattern} ({f'right {right}, wrong {wrong}' if right + wrong else 'taught, not tried yet'})")
    if len(lessons) > SHOW:
        print(f"({len(lessons) - SHOW} more not shown)")
    waiting = [r for r in rows if r["result"] == "open"]
    if waiting:
        print(f"OPEN here: {len(waiting)}. " + "; ".join(r["call"] for r in waiting[-3:]))
    if not rows and not lessons:
        print("Nothing recorded yet.")


def cmd_add(args: argparse.Namespace) -> None:
    root = project_root()
    if len(args.has.strip()) < 4 or "\n" in args.has:
        die("--has needs one line of at least 4 characters that will appear in the code, such as a table name")
    where = find(root, args.has)
    if where:
        die(f"'{args.has}' is already in {where}, so it cannot show whether this call was followed; pick text that is new")
    rows = load(calls_file(root))
    stamp = f"{root.name}|{args.feature}|{args.call}"
    new = {"id": hashlib.sha256(stamp.encode()).hexdigest()[:8], "date": date.today().isoformat(),
           "feature": args.feature, "call": args.call, "pattern": args.pattern, "kind": args.kind,
           "basis": args.basis, "decision": "declined" if args.declined else "accepted", "has": args.has,
           "model": args.model, "result": "open"}
    if any(r["id"] == new["id"] for r in rows):
        die("that call is already recorded")
    rows.append(new)
    save(calls_file(root), rows)
    share(rows)
    print(f"{new['id']} recorded as {new['decision']}")


def cmd_settle(args: argparse.Namespace) -> None:
    root = project_root()
    rows = load(calls_file(root))
    row = next((r for r in rows if r["id"] == args.id), None)
    if row is None:
        die(f"no call {args.id} in this project")
    row.update(result=args.result, evidence=args.why, by="person")
    save(calls_file(root), rows)
    share(rows)
    print(f"{args.id} is now {args.result}")


def cmd_teach(args: argparse.Namespace) -> None:
    text = " ".join(args.lesson.split())
    if len(text) < 20:
        die("say the situation and what goes wrong in it, for example: when a reviewer approves many items a day, "
            "approval becomes a reflex")
    path = shared_file()
    rows = load(path)
    if any(r["pattern"].strip().lower() == text.lower() for r in rows):
        die("that lesson is already saved")
    rows.append({"id": hashlib.sha256(text.lower().encode()).hexdigest()[:8], "pattern": text, "kind": "scope",
                 "basis": "known", "decision": "taught", "result": "taught", "model": None, "date": date.today().isoformat()})
    save(path, rows)
    print("saved for all your projects")


def cmd_forget(args: argparse.Namespace) -> None:
    path, text = shared_file(), " ".join(args.lesson.split()).lower()
    rows = load(path)
    kept = [r for r in rows if r["pattern"].strip().lower() != text]
    if len(kept) == len(rows):
        die("no lesson has exactly that text")
    save(path, kept)
    print(f"forgot {len(rows) - len(kept)}")


def cmd_score(_: argparse.Namespace) -> None:
    rows = [r for r in load(shared_file()) if r["result"] != "taught"]
    right, wrong = tally(rows)
    results = Counter(r["result"] for r in rows)
    print(f"{len(rows)} calls, {right + wrong} with a result")
    if not right + wrong:
        print("Too early to say if the advice is any good.")
        return
    print(f"right {right} (held {results['held']}, declined but came back {results['returned']}), reworked {wrong}")
    for label, key in (("kind", "kind"), ("basis", "basis"), ("model", "model")):
        for value in sorted({str(r.get(key)) for r in rows}):
            r, w = tally([x for x in rows if str(x.get(key)) == value])
            if r + w:
                print(f"  {label} {value}: right {r} of {r + w}")
    if right + wrong < 10:
        print("Fewer than 10 results: treat this as a hint, not a score.")


def cmd_init(args: argparse.Namespace) -> None:
    root = project_root()
    target = next((root / n for n in ("AGENTS.md", "CLAUDE.md") if (root / n).exists()), root / "AGENTS.md")
    text = target.read_text(encoding="utf-8") if target.exists() else ""
    if args.remove:
        for path in (root / "AGENTS.md", root / "CLAUDE.md"):
            old = path.read_text(encoding="utf-8") if path.exists() else ""
            new = re.sub(r"\n?" + re.escape(FENCE[0]) + r".*?" + re.escape(FENCE[1]) + r"\n?", "", old, flags=re.S)
            if new != old:
                path.write_text(new, encoding="utf-8")
                print(f"removed from {path.name}")
        return
    if FENCE[0] in text:
        print(f"already in {target.name}")
        return
    target.write_text((text.rstrip("\n") + "\n\n" if text else "") + BLOCK, encoding="utf-8")
    print(f"added two lines to {target.name}; undo with: init --remove")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="command", required=True)
    p = sub.add_parser("init")
    p.add_argument("--remove", action="store_true")
    p.set_defaults(run=cmd_init)
    p = sub.add_parser("look")
    p.add_argument("feature")
    p.set_defaults(run=cmd_look)
    p = sub.add_parser("add")
    for name in ("--feature", "--call", "--pattern", "--has"):
        p.add_argument(name, required=True)
    p.add_argument("--kind", choices=KINDS, required=True)
    p.add_argument("--basis", choices=("known", "guess"), default="guess")
    p.add_argument("--declined", action="store_true")
    p.add_argument("--model", default="unknown")
    p.set_defaults(run=cmd_add)
    p = sub.add_parser("settle")
    p.add_argument("id")
    p.add_argument("result", choices=("held", "reworked", "open"))
    p.add_argument("--why", required=True)
    p.set_defaults(run=cmd_settle)
    for name, run in (("teach", cmd_teach), ("forget", cmd_forget)):
        p = sub.add_parser(name)
        p.add_argument("lesson")
        p.set_defaults(run=run)
    sub.add_parser("score").set_defaults(run=cmd_score)
    args = ap.parse_args(argv)
    args.run(args)
    return 0


if __name__ == "__main__":
    sys.exit(main())
