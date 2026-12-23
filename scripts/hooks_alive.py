#!/usr/bin/env python3
"""Are youk's Claude Code hooks still recording? If not, where does the chain break?

Hooks fail silently by design, so when they stop, every report just looks quiet. This compares what
Claude Code did (its transcripts) with what the hooks recorded (the ledger), then checks each link:
registered, script on disk, and a test event through the registered command into a temp folder.

    python3 scripts/hooks_alive.py --root ~/.claude/youk

Reads only, apart from that temp folder. Prints counts, dates and paths of youk's own scripts, never
prompts. Exits 1 when Claude Code was used after the hooks last recorded anything.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "servers" / "shared"))
import events  # noqa: E402
from youk_paths import claude_config_dir  # noqa: E402

GRACE = timedelta(days=1)


def last_events(root: Path) -> dict[str, dict]:
    """{src: {"last": iso, "months": Counter}} over every project."""
    out: dict[str, dict] = {}
    base = root / "state" / "events"
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        for e in events.read_events(root, d.name):
            s = out.setdefault(e.get("src") or "-", {"last": "", "months": Counter()})
            s["last"] = max(s["last"], e.get("ts", ""))
            s["months"][e.get("ts", "")[:7]] += 1
    return out


def transcripts(projects: Path) -> dict:
    """Sessions by the month of their last entry, how each was started, and the newest one."""
    months, entry, last = Counter(), Counter(), ""
    for path in projects.glob("*/*.jsonl"):
        newest, how = "", "unknown"
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(row, dict):
                newest = max(newest, str(row.get("timestamp") or ""))
                how = str(row.get("entrypoint") or how)
        if newest:
            months[newest[:7]] += 1
            entry[how] += 1
            last = max(last, newest)
    return {"months": months, "started_by": entry, "last": last}


def registered(settings_file: Path) -> dict:
    """youk's hook commands in settings.json, by event, and the switches that turn hooks off."""
    if not settings_file.exists():
        return {"file": "missing", "commands": {}}
    try:
        data = json.loads(settings_file.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        return {"file": f"not valid JSON ({exc})", "commands": {}}
    commands: dict[str, list[str]] = {}
    for event, groups in (data.get("hooks") or {}).items():
        for group in groups or []:
            for hook in group.get("hooks") or []:
                command = str(hook.get("command", ""))
                if "plugin/scripts/" in command.replace("\\", "/"):
                    commands.setdefault(event, []).append(command)
    return {"file": "ok", "commands": commands, "all_off": bool(data.get("disableAllHooks")),
            "plugins": [k for k, on in (data.get("enabledPlugins") or {}).items() if on and "youk" in k],
            "kept_days": data.get("cleanupPeriodDays")}


def probe(command: str) -> str:
    """Send one harmless tool event through the registered command, into a temp youk root."""
    with tempfile.TemporaryDirectory() as tmp:
        payload = {"hook_event_name": "PostToolUse", "tool_name": "Bash", "cwd": tmp, "session_id": "probe",
                   "tool_use_id": "probe", "tool_input": {"command": "true"}, "tool_response": {}}
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PLUGIN_DATA"} | {"YOUK_ROOT": tmp}
        try:
            done = subprocess.run(command, shell=True, input=json.dumps(payload), text=True,
                                  capture_output=True, env=env, timeout=30)
        except subprocess.TimeoutExpired:
            return "timed out after 30 s"
        if list(Path(tmp).glob("state/events/*/*.jsonl")):
            return "works: the event was recorded"
        return f"recorded nothing (exit {done.returncode}) {done.stderr.strip()[-300:]}".strip()


def silent(last_use: str, last_hook: str) -> bool:
    if not last_use:
        return False
    if not last_hook:
        return True
    def when(ts: str) -> datetime:
        return datetime.fromisoformat(ts.replace("Z", "+00:00"))
    return when(last_use) - when(last_hook) > GRACE


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", type=Path, default=Path.home() / ".claude" / "youk")
    ap.add_argument("--claude-dir", type=Path, default=claude_config_dir())
    args = ap.parse_args(argv)
    root = args.root.expanduser()
    if not root.is_dir():
        print(f"no youk root at {root}", file=sys.stderr)
        return 2

    def months(c: Counter) -> str:
        return ", ".join(f"{m} {n}" for m, n in sorted(c.items())) or "none"

    seen = last_events(root)
    used = transcripts(args.claude_dir / "projects")
    reg = registered(args.claude_dir / "settings.json")
    for src in ("hook", "server"):
        s = seen.get(src, {"last": "", "months": Counter()})
        print(f"{src} events: last {s['last'][:19] or 'never'}; by month {months(s['months'])}")
    print(f"Claude Code transcripts: last {used['last'][:19] or 'none'}; by month {months(used['months'])}")
    print("  started by: " + (", ".join(f"{k} {n}" for k, n in used["started_by"].most_common()) or "none"))
    print(f"settings.json: {reg['file']}; all hooks off: {reg.get('all_off', False)}; "
          f"youk plugins on: {reg.get('plugins') or 'none'}; transcripts kept: {reg.get('kept_days') or 'default'}")
    print("registered for: " + (", ".join(sorted(reg["commands"])) or "nothing"))
    tap = next((c for cs in reg["commands"].values() for c in cs if "usage_tap.py" in c), None)
    if tap:
        print(f"  {tap}\n  test event: {probe(tap)}")
    head = subprocess.run(["git", "-C", str(root), "log", "-1", "--format=%h %cs"], capture_output=True, text=True)
    print(f"live youk checkout: {head.stdout.strip() or 'not a git checkout'}")
    if silent(used["last"], seen.get("hook", {}).get("last", "")):
        print("SILENT: Claude Code was used after the hooks last recorded anything.")
        return 1
    print("ALIVE: the hooks kept up with Claude Code.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
