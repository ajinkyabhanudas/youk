#!/usr/bin/env python3
"""What would the command guard have done in past sessions, and what would the hooks have cost?

Runs with every hook off. It reads the transcripts Claude Code keeps, puts each shell command
through the guard's own rules, and looks at what really happened next: a command the guard would have
stopped and that went through is something youk would have changed.

    python3 scripts/guard_replay.py            counts and cost, no commands shown
    python3 scripts/guard_replay.py --label    show each one that went through: was stopping it right?

Local, no model, nothing registered. Commands appear only with --label, on your screen. Labels are
saved as ids and verdicts in --labels, without the command.

Limits: the branch is the one Claude Code noted for the message. Staged files and other
directories cannot be seen afterwards, so the staged-* rules never fire here and `git -C` counts low.
"""
from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
for extra in ("servers/shared", "servers/core/src"):
    sys.path.insert(0, str(REPO / extra))
import contract_guard  # noqa: E402
from youk_paths import claude_config_dir  # noqa: E402

STYLE = frozenset({"pr-structure", "voice-pr-text"})
# Fixed before the first run (docs/value-plan/utility-plan.md, "Before youk goes back on").
RIGHT_SHARE, SESSIONS_PER_CATCH, MAX_MS = 0.9, 20, 100
SCRIPTS = {  # script -> (interpreter flags, tools it runs for, None for prompts)
    "pre_tool_use.py": ([], {"Bash", "Edit", "Write"}),
    "post_tool_use.py": ([], {"Bash", "Read", "Write", "Edit"}),
    "usage_tap.py": (["-S"], {"Bash", "Skill", "Edit", "Write"}),
    "user_prompt_submit.py": ([], None),
}


def _voice_tells(text: str) -> list[str]:
    from voice_fingerprint import check_text
    result = check_text(text)
    return result["tells_hard"] + result["tells_soft"] if result["gate"] == "BLOCKED" else []


def read_calls(projects: Path) -> tuple[list[dict], dict]:
    """Every tool call once (resumed sessions repeat them), with whether it went through."""
    calls: dict[str, dict] = {}
    failed: dict[str, bool] = {}
    sessions, prompts = {}, set()
    for path in sorted(projects.rglob("*.jsonl")):
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if not isinstance(entry, dict) or entry.get("type") not in ("user", "assistant"):
                continue
            session = str(entry.get("sessionId") or path.stem)
            sessions.setdefault(session, str(entry.get("entrypoint") or "unknown"))
            content = (entry.get("message") or {}).get("content")
            blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
            if entry["type"] == "user" and not entry.get("isMeta") and not entry.get("isSidechain") and (
                    isinstance(content, str) or any(b.get("type") == "text" for b in blocks)):
                prompts.add(entry.get("uuid"))
            for b in blocks:
                if b.get("type") == "tool_use" and b.get("id"):
                    calls.setdefault(b["id"], {
                        "id": b["id"], "tool": b.get("name", ""), "input": b.get("input") or {},
                        "cwd": entry.get("cwd") or "/", "branch": entry.get("gitBranch") or "",
                        "session": session, "ts": entry.get("timestamp", "")})
                elif b.get("type") == "tool_result":
                    failed[b.get("tool_use_id")] = bool(b.get("is_error"))
    for c in calls.values():
        c["went_through"] = failed.get(c["id"]) is False
    return list(calls.values()), {"sessions": sessions, "prompts": len(prompts)}


def replay(calls: list[dict]) -> list[dict]:
    """The calls the guard would have stopped, each with its first rule, as the hook does it."""
    hits = []
    real_branch, real_git = contract_guard.current_branch, contract_guard._run_git
    try:
        contract_guard._run_git = lambda cwd, *args: ""  # the repository is not what it was then
        for c in calls:
            command = c["input"].get("command")
            if c["tool"] != "Bash" or not isinstance(command, str):
                continue
            contract_guard.current_branch = lambda where, c=c: c["branch"] if where == c["cwd"] else ""
            found = contract_guard.first_violation(command, c["cwd"], _voice_tells)
            if found:
                hits.append({**c, "rule": found.rule})
    finally:
        contract_guard.current_branch, contract_guard._run_git = real_branch, real_git
    return hits


def dotenv_reads(calls: list[dict]) -> list[dict]:
    """.env files opened with the Read tool, which the guard does not watch."""
    return [c for c in calls if c["tool"] == "Read" and c["went_through"]
            and contract_guard._is_dotenv(str(c["input"].get("file_path", "")))]


def hook_ms(runs: int = 7) -> dict[str, float]:
    """Median wall time of each hook script on this machine, interpreter start included."""
    out = {}
    with tempfile.TemporaryDirectory() as tmp:
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_PLUGIN_DATA"} | {"YOUK_ROOT": tmp}
        payload = json.dumps({"session_id": "cost", "cwd": tmp, "tool_name": "Bash", "tool_use_id": "t",
                              "tool_input": {"command": "true"}, "tool_response": {},
                              "prompt": "add a test for the parser", "hook_event_name": "PostToolUse"})
        for script, (flags, _) in SCRIPTS.items():
            times = []
            for _ in range(runs):
                start = time.perf_counter()
                done = subprocess.run([sys.executable, *flags, str(REPO / "plugin" / "scripts" / script)],
                                      input=payload, text=True, capture_output=True, env=env, timeout=30)
                times.append((time.perf_counter() - start) * 1000)
                if done.returncode:
                    raise RuntimeError(f"{script} exited {done.returncode}: {done.stderr[-300:]}")
            out[script] = statistics.median(times)
    return out


def verdict(sessions: int, safety: list[dict], labels: dict[str, str], guard_ms: float) -> list[str]:
    through = [h for h in safety if h["went_through"]]
    judged = [labels[h["id"]] for h in through if h["id"] in labels]
    right = judged.count("right")
    out = []
    if len(judged) < len(through):
        out.append(f"  right calls: {len(through) - len(judged)} of {len(through)} not labelled yet (--label)")
    else:
        ok = bool(judged) and right / len(judged) >= RIGHT_SHARE
        out.append(f"  right calls: {right} of {len(judged)} (needs 9 in 10): {'PASS' if ok else 'FAIL'}")
        ok = right * SESSIONS_PER_CATCH >= sessions
        out.append(f"  right catches: {right} in {sessions} sessions (needs 1 in {SESSIONS_PER_CATCH}): "
                   f"{'PASS' if ok and right else 'FAIL'}")
    out.append(f"  delay per shell command: {guard_ms:.0f} ms (needs under {MAX_MS}): "
               f"{'PASS' if guard_ms < MAX_MS else 'FAIL'}")
    return out


def ask(hits: list[dict], labels: dict[str, str], path: Path) -> None:
    todo = [h for h in hits if h["went_through"] and h["id"] not in labels]
    for i, h in enumerate(todo, 1):
        said = contract_guard.RULES[h["rule"]][0]
        print(f"\n[{i} of {len(todo)}] {h['ts'][:16]}  {Path(h['cwd']).name}  branch {h['branch'] or '?'}\n"
              f"  rule: {said}\n  command: {h['input']['command'][:600]}")
        answer = ""
        while answer not in ("y", "n", "s", "q"):
            answer = input("  Would stopping it have been right? y / n / s to skip / q to quit: ").strip().lower()
        if answer == "q":
            return
        if answer != "s":
            labels[h["id"]] = "right" if answer == "y" else "wrong"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(labels, indent=1), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projects", type=Path, default=claude_config_dir() / "projects")
    ap.add_argument("--labels", type=Path, default=Path.home() / "youk-eval" / "guard-labels.json")
    ap.add_argument("--label", action="store_true", help="judge each safety hit that went through")
    args = ap.parse_args(argv)
    if not args.projects.is_dir():
        print(f"no transcripts at {args.projects}", file=sys.stderr)
        return 2
    calls, seen = read_calls(args.projects)
    sessions = len(seen["sessions"])
    if not sessions:
        print(f"no sessions in {args.projects}", file=sys.stderr)
        return 2
    hits = replay(calls)
    safety = [h for h in hits if h["rule"] not in STYLE]
    labels = json.loads(args.labels.read_text(encoding="utf-8")) if args.labels.exists() else {}
    if args.label:
        ask(safety, labels, args.labels)
        print()

    bash = sum(c["tool"] == "Bash" for c in calls)
    days = sorted(c["ts"][:10] for c in calls if c["ts"])
    print(f"Guard replay: {sessions} sessions, {bash} shell commands, {days[0] if days else '-'} to "
          f"{days[-1] if days else '-'}")
    print("  started by: " + ", ".join(f"{k} {n}" for k, n in Counter(seen["sessions"].values()).most_common()))
    for name, group in (("Safety rules", safety), ("PR style rules", [h for h in hits if h["rule"] in STYLE])):
        through = [h for h in group if h["went_through"]]
        print(f"\n{name}: would have stopped {len(group)}; {len(through)} of those went through, "
              f"in {len({h['session'] for h in through})} sessions")
        for rule, n in Counter(h["rule"] for h in group).most_common():
            mine = [h for h in through if h["rule"] == rule]
            marks = Counter(labels.get(h["id"], "unlabelled") for h in mine)
            print(f"  {rule}: {n}, went through {len(mine)}"
                  + (f" ({', '.join(f'{k} {v}' for k, v in sorted(marks.items()))})" if mine else ""))
        print("  by who started it: " + (", ".join(
            f"{k} {n}" for k, n in Counter(seen["sessions"][h["session"]] for h in through).most_common()) or "none"))
    print(f"\nNot covered today: .env opened with the Read tool, {len(dotenv_reads(calls))} times")

    ms = hook_ms()
    tools = Counter(c["tool"] for c in calls)
    total = {s: ms[s] * (seen["prompts"] if on is None else sum(tools[t] for t in on))
             for s, (_, on) in SCRIPTS.items()}
    guard = ms["pre_tool_use.py"] * tools["Bash"]
    print("\nCost on this machine, had the hooks been on")
    print("  each run: " + ", ".join(f"{s} {t:.0f} ms" for s, t in ms.items()))
    print(f"  all hooks: {sum(total.values()) / sessions / 1000:.1f} s per session, start hook not counted, "
          "plus the 1,932-token brief")
    print(f"  guard alone, shell commands only: {guard / sessions / 1000:.1f} s per session, "
          "no tokens unless it stops something")
    print("\nBar for turning the guard on")
    print("\n".join(verdict(sessions, safety, labels, ms["pre_tool_use.py"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
