"""Make a sheet of the owner's replies to an agent's reports, for counting how often they had to change the direction.

python3 count.py --since 2026-12-24 [--root ~/.claude/projects] [--skip youk] --out sheet.md

Reads local Claude Code transcripts only and sends nothing anywhere. The sheet holds private text: do not commit it."""
import argparse
import json
import re
from pathlib import Path

NOT_TYPED = re.compile(r"(<task-notif|<command|<local|Caveat|\[Request|\[SYSTEM|<wake|<agent-|This session is being|Base directory|Another Claude)")
WRAPPED = re.compile(r"<(system-reminder|ide_\w+|pasted_content)[^>]*>.*?</\1[^>]*>", re.S)


def turns(path):
    """(time, who, text) for each message a person typed and each text the agent wrote."""
    out = []
    for line in path.read_text(errors="replace").splitlines():
        try:
            e = json.loads(line)
        except ValueError:
            continue
        if not isinstance(e, dict) or e.get("type") not in ("user", "assistant") or e.get("isSidechain") or e.get("isMeta") or e.get("isCompactSummary"):
            continue
        c = (e.get("message") or {}).get("content") or ""
        text = c if isinstance(c, str) else "\n".join(b.get("text", "") for b in c if b.get("type") == "text")
        text = WRAPPED.sub("", text).strip()
        if text and not (e["type"] == "user" and NOT_TYPED.match(text)):
            out.append((e.get("timestamp", ""), e["type"], text))
    return out


def moments(path):
    """Replies that follow a real report (300+ characters), from the owner's third message on: the rule used for the baseline."""
    seq, typed, report = turns(path), 0, ""
    for when, who, text in seq:
        if who == "assistant":
            report = text if len(text) >= 300 else report
            continue
        if typed >= 2 and report:
            yield when, report, text
        typed, report = typed + 1, ""


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--since", required=True)
    a.add_argument("--root", default="~/.claude/projects")
    a.add_argument("--skip", action="append", default=[], help="leave out transcript folders whose name contains this")
    a.add_argument("--out", required=True)
    a = a.parse_args()
    root = Path(a.root).expanduser()
    if not root.is_dir():
        raise SystemExit(f"no transcripts at {root}")
    rows, seen = [], set()
    for path in sorted(root.glob("*/*.jsonl")):
        if any(s in path.parent.name for s in a.skip):
            continue
        for when, report, reply in moments(path):
            if when[:10] >= a.since and (when, reply) not in seen:
                seen.add((when, reply))
                rows.append((when, " ".join(report.split())[-1500:], " ".join(reply.split())[:1500]))
    rows.sort()
    Path(a.out).write_text("\n\n".join(f"## {i}\nREPORT (end): {r}\nREPLY: {t}" for i, (_, r, t) in enumerate(rows)) + "\n")
    print(f"{len(rows)} replies since {a.since} in {a.out}" + ("" if len(rows) >= 50 else ". Fewer than 50: too early to judge"))


if __name__ == "__main__":
    main()
