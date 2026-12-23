#!/usr/bin/env python3
"""Check youk's contracts and learned patterns against what happened later (S21).

    python3 scripts/consolidate_memory.py                 report only, writes nothing
    python3 scripts/consolidate_memory.py --apply         write the verification rows
    python3 scripts/consolidate_memory.py --confirm ID    the owner confirms an entry
    python3 scripts/consolidate_memory.py --demote ID     stop loading an entry (kept in its file)
    python3 scripts/consolidate_memory.py --restore ID    bring a demoted entry back

Flagged: a later correction in the same project says nearly the same thing, so the entry was
either wrong or not followed. It keeps loading; look at it. Unconfirmed: nothing has confirmed
it for N sessions (default 20). That is a list to look through, not a verdict: most entries can only
be confirmed by you, so nothing is ever demoted automatically.
Uses the ledger and corrections log only. Run it by hand; it never runs at session start.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "servers" / "shared"))
import memory_verification as mv  # noqa: E402


def default_root() -> Path:
    for var in ("YOUK_ROOT", "CLAUDE_PLUGIN_DATA"):
        if os.environ.get(var):
            return Path(os.environ[var])
    return Path.home() / ".claude" / "youk"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=None, help="youk root (default: YOUK_ROOT, "
                    "CLAUDE_PLUGIN_DATA, then ~/.claude/youk)")
    ap.add_argument("--sessions", type=int, default=mv.DEFAULT_SESSIONS,
                    help="sessions without confirmation before an entry is listed as unconfirmed")
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--apply", action="store_true", help="write the rows (default: report only)")
    group.add_argument("--confirm", metavar="ID")
    group.add_argument("--demote", metavar="ID")
    group.add_argument("--restore", metavar="ID")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)
    root = args.root or default_root()
    if not root.is_dir():
        print(f"no youk root at {root}", file=sys.stderr)
        return 2
    how = next((h for h in ("confirm", "demote", "restore") if getattr(args, h)), None)
    if how:
        try:
            row = mv.set_status(root, getattr(args, how), how)
        except KeyError as e:
            print(e.args[0], file=sys.stderr)
            return 1
        print(f"{row['id']}: {row['status']}, verified_by {row['verified_by']}")
        return 0
    if args.sessions < 1:
        print("--sessions must be at least 1", file=sys.stderr)
        return 2
    report = mv.consolidate(root, sessions=args.sessions, apply=args.apply)
    if args.json:
        print(json.dumps(report, indent=2))
        return 0
    print(f"{report['entries']} entries ({report['new']} new); confirmed {len(report['confirmed'])}, "
          f"flagged {len(report['flagged'])}, unconfirmed {len(report['unconfirmed'])}, "
          f"restored {len(report['restored'])}.")
    for label in ("flagged", "unconfirmed"):
        for entry_id in report[label]:
            text = report["texts"].get(entry_id, "")
            print(f"  {label:11} {entry_id}  {text[:90]}")
    if not args.apply:
        print("Report only. Run with --apply to write it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
