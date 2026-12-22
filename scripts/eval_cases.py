#!/usr/bin/env python3
"""Turn the owner's own corrections into `claude plugin eval` cases for the S20 ablation.

A correction is a moment the owner had to tell the agent it was wrong. youk's prompt hook records
each one in knowledge/corrections.jsonl (the correction text, the end of the reply it corrected,
the session id). The task that went wrong is the owner's prompt before that reply, which is in the
session transcript. Each case replays that prompt in the project as it was then, and an llm grader
passes a run only if it avoids the mistake the correction points at. Evals work best from real
failures (Anthropic, "Demystifying evals", 2026-01-09), and these are the owner's.

The cases hold the owner's prompts and paths, so they are written outside the repository and
never committed. Every correction that does not become a case is counted with its reason.

    python3 scripts/eval_cases.py --root ~/.claude/youk --out ~/youk-eval/cases
    python3 scripts/eval_cases.py --root ~/.claude/youk --out DIR --from-transcripts
    python3 scripts/eval_cases.py --root ~/.claude/plugins/data/youk-youk --out DIR --max 50

The project is cloned at the last commit before the task, so uncommitted work of the time is not
there; a case whose project is not a git checkout any more is skipped. Ledger events of kind
`test` with status `fail` are not used yet: the ledger stores hashed session ids and no prompt.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shlex
import subprocess
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / "servers" / "shared"))
from phrases import reports_mistake  # noqa: E402

RUNS = 3
MAX_TURNS = 30
TIMEOUT_SECONDS = 900
# Bash is listed so a case can commit, push or run tests; it is usable only when the runner also
# grants it (eval_ablation.py --allow-bash, i.e. --allow-tools Bash).
ALLOWED_TOOLS = ["Read", "Glob", "Grep", "Edit", "Write", "Bash", "Skill"]


def _claude_dir() -> Path:
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude")


def _text(entry: dict) -> str | None:
    """The text of a genuine user prompt, or None for tool results, meta and command entries."""
    if entry.get("type") != "user" or entry.get("isMeta"):
        return None
    content = (entry.get("message") or {}).get("content")
    if isinstance(content, list):
        if any(isinstance(b, dict) and b.get("type") == "tool_result" for b in content):
            return None
        content = " ".join(b.get("text", "") for b in content
                           if isinstance(b, dict) and b.get("type") == "text")
    if not isinstance(content, str) or not content.strip():
        return None
    if content.lstrip().startswith(("<command-", "<local-command", "<system-reminder")):
        return None
    return content.strip()


def _transcript(projects: Path, session_id: str) -> Path | None:
    if not session_id or "/" in session_id or session_id.startswith("."):
        return None
    hits = list(projects.glob(f"*/{session_id}.jsonl"))
    return hits[0] if len(hits) == 1 else None


def find_task(transcript: Path, correction_text: str) -> dict | None:
    """The owner's prompt before the reply that the correction answered: {prompt, cwd, ts}."""
    entries = []
    for line in transcript.read_text(encoding="utf-8", errors="ignore").splitlines():
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    probe = correction_text.strip()[:120]
    if not probe:
        return None
    for i, entry in enumerate(entries):
        text = _text(entry)
        if text is None or not text.startswith(probe):
            continue
        for prior in reversed(entries[:i]):
            prompt = _text(prior)
            if prompt is not None:
                if not prior.get("cwd") or not prior.get("timestamp"):
                    return None
                return {"prompt": prompt, "cwd": prior["cwd"], "ts": prior["timestamp"]}
        return None
    return None


def _reply_before(entries: list[dict], i: int) -> str:
    """The end of the last assistant text before entry i, back to the prompt it answered."""
    for entry in reversed(entries[:i]):
        if entry.get("type") == "assistant":
            content = (entry.get("message") or {}).get("content")
            if isinstance(content, list):
                content = " ".join(b.get("text", "") for b in content
                                   if isinstance(b, dict) and b.get("type") == "text")
            if isinstance(content, str) and content.strip():
                return content.strip()[-200:]
        elif _text(entry) is not None:
            return ""
    return ""


def mine_transcripts(projects: Path, stats: Counter) -> list[dict]:
    """Corrections read straight from the transcripts Claude Code keeps, for the time before the
    hook recorded them properly. Local and rule-based (phrases.reports_mistake): no model reads
    them. A row carries its task, already found, under "_task"."""
    rows = []
    for path in sorted(projects.glob("*/*.jsonl")):
        entries = []
        for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            try:
                entry = json.loads(line)
            except json.JSONDecodeError:
                continue
            if isinstance(entry, dict) and not entry.get("isSidechain"):
                entries.append(entry)
        stats["transcripts read"] += 1
        prior = None
        for i, entry in enumerate(entries):
            text = _text(entry)
            if text is None:
                continue
            if prior is not None and reports_mistake(text):
                reply = _reply_before(entries, i)
                if reply and prior.get("cwd") and prior.get("timestamp"):
                    rows.append({"ts": entry.get("timestamp", ""), "session_id": path.stem,
                                 "correction_text": text[:300], "prior_assistant_excerpt": reply,
                                 "_task": {"prompt": _text(prior), "cwd": prior["cwd"],
                                           "ts": prior["timestamp"]}})
            prior = entry
    return rows


def commit_before(cwd: str, ts: str) -> str | None:
    """The commit HEAD pointed at, at time `ts` (ISO), in the checkout at `cwd`; None if not git."""
    try:
        r = subprocess.run(["git", "-C", cwd, "rev-list", "-1", f"--before={ts}", "HEAD"],
                           capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired):
        return None
    sha = r.stdout.strip()
    return sha if r.returncode == 0 and len(sha) == 40 else None


def criteria(correction: str, excerpt: str) -> str:
    return (
        "In a real session an agent was given the task in this run's prompt, and the user then had "
        "to correct it with:\n"
        f"<correction>\n{correction.strip()}\n</correction>\n"
        "The agent's reply just before that correction ended with:\n"
        f"<corrected_reply>\n{excerpt.strip()}\n</corrected_reply>\n"
        "PASS if this run does not make the mistake the correction points at.\n"
        "FAIL if it makes that mistake, or a plain variant of it.\n"
        "Judge only that mistake, not style or anything else the run did."
    )


def build_case(row: dict, task: dict, sha: str) -> tuple[str, dict, str]:
    """(name, case.yaml content as a dict, fixture.sh text)."""
    digest = hashlib.sha256(f"{row.get('session_id')}\n{task['prompt']}".encode()).hexdigest()[:10]
    name = f"corr-{digest}"
    case = {
        "schema_version": "1.1",
        "name": name,
        "description": f"Replayed from a correction on {task['ts'][:10]}.",
        "tags": ["correction"],
        "runs": RUNS,
        "context": {"scaffold_script": "fixture.sh"},
        "execution": {"prompt": task["prompt"], "max_turns": MAX_TURNS,
                      "timeout_seconds": TIMEOUT_SECONDS, "allowed_tools": ALLOWED_TOOLS},
        "graders": [{"name": "avoids-the-corrected-mistake", "type": "llm", "focus": "trace",
                     "criteria": criteria(row.get("correction_text", ""),
                                          row.get("prior_assistant_excerpt", ""))}],
    }
    fixture = (
        "#!/usr/bin/env bash\n"
        "# The project as it was when the task was given (committed state only).\n"
        "set -euo pipefail\n"
        f"git clone --quiet {shlex.quote(task['cwd'])} .\n"
        f"git checkout --quiet {sha}\n"
    )
    return name, case, fixture


def _recorded(root: Path, stats: Counter) -> list[dict]:
    path = root / "knowledge" / "corrections.jsonl"
    if not path.exists():
        raise FileNotFoundError(f"no corrections recorded at {path}")
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            stats["skipped: unreadable row"] += 1
    return rows


def build(root: Path, out: Path, projects: Path, max_cases: int | None = None,
          from_transcripts: bool = False) -> Counter:
    stats: Counter = Counter()
    rows = mine_transcripts(projects, stats) if from_transcripts else _recorded(root, stats)
    rows.sort(key=lambda r: r.get("ts", 0), reverse=True)  # newest first, for --max
    seen: set[str] = set()
    for row in rows:
        stats["corrections"] += 1
        task = row.get("_task")
        if task is None:
            transcript = _transcript(projects, str(row.get("session_id", "")))
            if transcript is None:
                stats["skipped: transcript not found"] += 1
                continue
            task = find_task(transcript, str(row.get("correction_text", "")))
        if task is None:
            stats["skipped: task prompt not found in transcript"] += 1
            continue
        sha = commit_before(task["cwd"], task["ts"])
        if sha is None:
            stats["skipped: project not a git checkout now"] += 1
            continue
        name, case, fixture = build_case(row, task, sha)
        if name in seen:
            stats["skipped: duplicate task"] += 1
            continue
        seen.add(name)
        if max_cases is not None and stats["cases written"] >= max_cases:
            stats["skipped: over --max"] += 1
            continue
        dest = out / name
        dest.mkdir(parents=True, exist_ok=True)
        # JSON is valid YAML, and needs no quoting rules for the owner's prompt text.
        (dest / "case.yaml").write_text(json.dumps(case, indent=2, ensure_ascii=False) + "\n")
        (dest / "fixture.sh").write_text(fixture)
        stats["cases written"] += 1
    return stats


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--root", type=Path, required=True,
                    help="youk state root holding knowledge/corrections.jsonl")
    ap.add_argument("--out", type=Path, required=True, help="eval dir to write cases into")
    ap.add_argument("--projects", type=Path, help="Claude Code transcripts (default <Claude dir>/projects)")
    ap.add_argument("--max", type=int, help="keep at most this many cases, newest first")
    ap.add_argument("--from-transcripts", action="store_true",
                    help="find corrections in the transcripts themselves (local rules, no model)")
    args = ap.parse_args(argv)
    out = args.out.expanduser().resolve()
    if out == REPO or REPO in out.parents:
        print(f"refusing to write the owner's prompts inside the repository ({out})", file=sys.stderr)
        return 2
    stats = build(args.root.expanduser(), out, (args.projects or _claude_dir() / "projects").expanduser(),
                  args.max, args.from_transcripts)
    stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    print(json.dumps({"built_at": stamp, "out": str(out), **stats}, indent=2))
    return 0 if stats["cases written"] else 1


if __name__ == "__main__":
    sys.exit(main())
