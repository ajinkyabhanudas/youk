"""
Shared utilities for youk hooks.

All hooks are read-only against youk state files — they never write to the
knowledge store directly (that's MCP tools' job). They only write to state/
ephemeral files and produce JSON output for Claude Code.

Token estimation: characters / 4 is a good approximation for English text.
We use transcript character count as a proxy since hooks have no API to
query actual token usage.
"""
from __future__ import annotations
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "servers" / "shared"))
from contracts import global_contracts, project_contracts  # noqa: E402
from phrases import PUSHBACK_PHRASES, is_pushback  # noqa: E402
from project_identity import project_slug  # noqa: E402


# ── Path resolution ────────────────────────────────────────────────────────────

def own_install() -> Path | None:
    """The youk install this hook script belongs to (<youk>/plugin/scripts/<this file>).

    Hooks are registered in settings.json by the absolute path of their install, so this is the
    install the user meant. Without it, an install anywhere but ~/.claude/youk (YOUK_HOME, ~/.youk
    for Codex, a CLAUDE_CONFIG_DIR) left every hook a silent no-op."""
    root = Path(__file__).resolve().parent.parent.parent
    return root if (root / "servers" / "shared" / "youk_paths.py").is_file() else None


def plugin_data_root() -> Path | None:
    """The plugin data dir when Claude Code runs this hook from an installed plugin.

    A marketplace install lives in a cache folder that is replaced on every update, so state
    written next to the scripts would be lost. Claude Code sets CLAUDE_PLUGIN_DATA for plugin
    hooks only; hooks registered in settings.json by install.sh never see it."""
    env = os.environ.get("CLAUDE_PLUGIN_DATA")
    if not env:
        return None
    p = Path(env)
    p.mkdir(parents=True, exist_ok=True)
    return p


def plugin_mode() -> bool:
    """True when this hook runs from the no-Docker plugin. That install has no youk-core or
    youk-code server, so nudges must not send the model to their tools."""
    return bool(os.environ.get("CLAUDE_PLUGIN_DATA"))


def youk_root() -> Path | None:
    """Where this hook keeps state: YOUK_ROOT from env, else the plugin data dir when run as a
    plugin, else the install this script is in, else the old default.

    A set YOUK_ROOT is final: if it does not exist the hook does nothing, rather than writing
    into some other install."""
    env = os.environ.get("YOUK_ROOT")
    if env:
        p = Path(env)
        return p if p.exists() else None
    data = plugin_data_root()
    if data is not None:
        return data
    mine = own_install()
    if mine is not None:
        return mine
    default = Path.home() / ".claude" / "youk"
    if default.exists():
        return default
    return None


def slug_from_cwd(cwd: str) -> str:
    return project_slug(cwd)


# ── State file readers ─────────────────────────────────────────────────────────

def load_contracts(root: Path, slug: str) -> list[str]:
    return project_contracts(root, slug)


def load_global_contracts(root: Path, cap: int = 10) -> list[str]:
    """Defaults first, then the best-supported live learnings (servers/shared/contracts.py)."""
    return global_contracts(root, cap, defaults_root=shipped_root(root))


def shipped_root(root: Path) -> Path:
    """Where the files youk ships (config/, knowledge/default-contracts.md) are read from. That
    is the state root itself, except when the root is the plugin data dir: it holds state only,
    and the shipped files are in the install this script runs from."""
    data = os.environ.get("CLAUDE_PLUGIN_DATA")
    if data and Path(root).resolve() == Path(data).resolve():
        return own_install() or root
    return root


def load_session_plan(root: Path, slug: str) -> list[str]:
    plan_file = root / "state" / "session-plan.json"
    if not plan_file.exists():
        return []
    try:
        data = json.loads(plan_file.read_text())
        if slug and data.get("slug") and data["slug"] != slug:
            return []
        return data.get("plan", [])
    except Exception:
        return []


def load_active_task(root: Path, slug: str = "") -> dict:
    """The working state post_tool_use keeps for a project. With a slug, that project's file or
    the legacy flat file, never another project's: the most recent one could be anywhere."""
    if slug:
        f = root / "state" / "sessions" / slug / "active_task.json"
        if f.exists():
            try:
                return json.loads(f.read_text())
            except Exception:
                return {}
    # Without a slug (old callers): the most recently written active_task.json
    sessions_dir = root / "state" / "sessions"
    if not slug and sessions_dir.exists():
        candidates = sorted(
            sessions_dir.glob("*/active_task.json"),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if candidates:
            try:
                return json.loads(candidates[0].read_text())
            except Exception:
                pass
    # Legacy flat path
    f = root / "state" / "active_task.json"
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text())
    except Exception:
        return {}


def load_decisions(root: Path, slug: str, max_decisions: int = 3) -> list[str]:
    f = root / "knowledge" / "projects" / slug / "decisions.md"
    if not f.exists():
        return []
    lines = f.read_text().splitlines()
    decisions: list[str] = []
    current: list[str] = []
    for line in lines:
        if line.startswith("## ") and current:
            decisions.append("\n".join(current))
            current = [line]
        elif line.strip():
            current.append(line)
    if current:
        decisions.append("\n".join(current))
    # Return last N, compressed to heading + first body line
    result = []
    for d in decisions[-max_decisions:]:
        parts = d.strip().splitlines()
        heading = parts[0] if parts else ""
        body = next((p for p in parts[1:] if p.strip()), "")
        result.append(f"{heading}: {body}".strip())
    return result


# ── Intent extraction ─────────────────────────────────────────────────────────

_STOP_WORDS = {
    "the", "a", "an", "and", "or", "not", "in", "on", "at", "from",
    "to", "with", "by", "for", "of", "it", "is", "i", "we", "you",
    "can", "do", "this", "that", "what", "how", "why", "when", "where",
    "me", "my", "our", "your", "its", "be", "has", "have",
    "are", "was", "were", "will", "would", "could", "should",
    "just", "also", "now", "then",
}


def extract_intent_keywords(prompt: str) -> set[str]:
    words = prompt.lower().split()
    return {w.strip(".,!?:;\"'()[]") for w in words
            if len(w) > 3 and w not in _STOP_WORDS}


def contract_matches_intent(contract: str, keywords: set[str]) -> bool:
    """Return True if contract contains any intent keyword, or if no keywords given."""
    if not keywords:
        return True  # no intent filter — include everything
    contract_words = set(contract.lower().split())
    return bool(contract_words & keywords)


# ── Intent-gated brief builder ────────────────────────────────────────────────

def build_intent_gated_brief(
    root: Path,
    slug: str,
    intent_keywords: set[str],
    include_active_task: bool = True,
) -> str:
    """
    Build a minimal brief (~100-200 tokens) gated on intent keywords.

    Philosophy: index model, not dump model.
    - Contracts matching intent: verbatim
    - Contracts not matching: count only ("N others in contracts.md")
    - Decisions: heading + one line, most recent 3 only
    - Active task: always included (it's always relevant)
    - Session plan: first non-warning item only
    """
    contracts = load_contracts(root, slug)
    global_contracts = load_global_contracts(root)
    all_contracts = global_contracts + contracts

    matching = [c for c in all_contracts if contract_matches_intent(c, intent_keywords)]
    non_matching_count = len(all_contracts) - len(matching)

    active_task = load_active_task(root, slug) if include_active_task else {}
    decisions = load_decisions(root, slug, max_decisions=3)
    plan = load_session_plan(root, slug)
    resume_item = next((p for p in plan if p and not p.startswith("⚠")), "")

    lines: list[str] = ["[YOUK BRIEF]"]

    if matching:
        lines.append("Contracts (active):")
        for c in matching:
            lines.append(f"  {c}")
    if non_matching_count > 0:
        lines.append(f"  +{non_matching_count} others in contracts.md")

    if active_task:
        task_label = active_task.get("task", "")
        files = ", ".join(active_task.get("files_touched", [])[:3])
        last_signal = active_task.get("last_signal", "")
        parts = [f"Active: {task_label}"]
        if files:
            parts.append(f"files: {files}")
        if last_signal:
            parts.append(f"last: {last_signal[:80]}")
        lines.append(" | ".join(parts))

    if resume_item:
        lines.append(f"Resume: {resume_item[:120]}")

    if decisions:
        lines.append("Decisions: " + " / ".join(d[:60] for d in decisions))

    lines.append("[/YOUK BRIEF]")
    return "\n".join(lines)


# ── Transcript analysis ───────────────────────────────────────────────────────

def estimate_context_tokens(transcript_path: str) -> int:
    """
    Estimate total context tokens from transcript character count.
    Uses chars/4 approximation. Returns 0 if transcript unreadable.
    """
    try:
        text = Path(transcript_path).read_text(encoding="utf-8", errors="ignore")
        return len(text) // 4
    except Exception:
        return 0


def extract_recent_tool_outputs(transcript_path: str, max_outputs: int = 3) -> list[dict]:
    """
    Extract the most recent tool_use + tool_result pairs from the transcript.
    Returns list of {tool_name, output_chars, output_snippet}.
    """
    results = []
    try:
        lines = Path(transcript_path).read_text(errors="ignore").splitlines()
        for line in reversed(lines):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                content = entry.get("message", {}).get("content", [])
                if not isinstance(content, list):
                    continue
                for block in content:
                    if block.get("type") == "tool_result":
                        output = str(block.get("content", ""))
                        results.append({
                            "output_chars": len(output),
                            "output_snippet": output[:120],
                        })
                        if len(results) >= max_outputs:
                            return results
            except (json.JSONDecodeError, KeyError):
                continue
    except Exception:
        pass
    return results


# ── Ambient intelligence: task size + session-end detection ──────────────────

# M+ build signals — phrases that indicate a feature/refactor task is starting
_BUILD_SIGNALS = [
    "let's add", "let's build", "let's implement", "let's create", "let's refactor",
    "add a ", "add the ", "build a ", "build the ", "implement ", "create a ", "create the ",
    "i want to add", "i want to build", "i want to implement", "i want to create",
    "we need to add", "we need to build", "we need to implement",
    "can you add", "can you build", "can you implement", "can you create",
    "new feature", "new endpoint", "new component", "new module",
    "refactor ", "migrate ", "redesign ", "overhaul ",
]

# Route-task gate warning — suppressed after N warnings per session
_ROUTE_WARNING_SUPPRESS_AFTER = 3
_HOOK_WARNINGS_FILE = "state/hook-warnings.jsonl"


def load_routes_yaml_signals(root: Path) -> list[str]:
    """
    Load M/L/XL build signals from config/routes.yaml.

    Falls back to _BUILD_SIGNALS when routes.yaml is absent or unparseable.
    Merges signals from M, L, and XL size buckets — all imply M+ routing.
    """
    try:
        import yaml  # type: ignore[import-untyped]
        routes_file = shipped_root(root) / "config" / "routes.yaml"
        if not routes_file.exists():
            return list(_BUILD_SIGNALS)
        data = yaml.safe_load(routes_file.read_text())
        task_sizes = data.get("task_sizes", {})
        combined: list[str] = []
        for size in ("M", "L", "XL"):
            combined.extend(task_sizes.get(size, {}).get("signals", []))
        return combined if combined else list(_BUILD_SIGNALS)
    except Exception:
        return list(_BUILD_SIGNALS)


def route_task_ran_this_session(root: Path, slug: str) -> bool:
    """
    Check whether route_task was called at any point this session for this slug.

    Session boundary: route-task-ran.json must have been written AFTER the
    session-open.json file (both written at session start / first tool call).
    If session-open.json is absent, falls back to same-calendar-day (mtime) check —
    a flag file from yesterday is treated as a prior session.
    """
    import datetime as _dt
    flag_file = root / "state" / "sessions" / slug / "route-task-ran.json"
    if not flag_file.exists():
        return False
    try:
        raw = json.loads(flag_file.read_text())
        entries = raw if isinstance(raw, list) else [raw]
        # Check slug match first
        slug_match = any(e.get("slug") == slug for e in entries)
        if not slug_match:
            return False
        # Session boundary check: route-task-ran.json must be newer than session-open.json
        # Prefer per-slug open.json; fall back to legacy flat file.
        _slug_open = root / "state" / "sessions" / slug / "open.json"
        open_file = _slug_open if _slug_open.exists() else root / "state" / "session-open.json"
        if open_file.exists():
            open_mtime = open_file.stat().st_mtime
            flag_mtime = flag_file.stat().st_mtime
            if flag_mtime < open_mtime:
                return False  # route-task-ran is from a prior session
        else:
            # No session-open.json — fall back to same-calendar-day check.
            # A flag written yesterday is a prior session; only today's flag counts.
            flag_mtime = flag_file.stat().st_mtime
            flag_day = _dt.date.fromtimestamp(flag_mtime)
            if flag_day != _dt.date.today():
                return False  # flag from a different calendar day = stale
        return True
    except Exception:
        return False


def count_route_warnings_this_session(root: Path, slug: str) -> int:
    """Count route_task warnings already emitted this session for this slug."""
    warnings_file = root / _HOOK_WARNINGS_FILE
    if not warnings_file.exists():
        return 0
    try:
        _slug_open = root / "state" / "sessions" / slug / "open.json"
        open_file = _slug_open if _slug_open.exists() else root / "state" / "session-open.json"
        session_start = 0.0
        if open_file.exists():
            session_start = open_file.stat().st_mtime
        count = 0
        for line in warnings_file.read_text().splitlines():
            if not line.strip():
                continue
            entry = json.loads(line)
            if entry.get("slug") != slug or entry.get("type") != "route_missing":
                continue
            if entry.get("ts", 0.0) >= session_start:
                count += 1
        return count
    except Exception:
        return 0


def log_route_warning(root: Path, slug: str) -> None:
    """Append a route_missing warning entry to hook-warnings.jsonl."""
    import time
    warnings_file = root / _HOOK_WARNINGS_FILE
    try:
        warnings_file.parent.mkdir(parents=True, exist_ok=True)
        entry = json.dumps({"type": "route_missing", "slug": slug, "ts": time.time()})
        with warnings_file.open("a") as f:
            f.write(entry + "\n")
    except Exception:
        pass


def build_direction_gate_nudge() -> str:
    """The plugin-mode nudge for a larger task: route_task does not exist there, so ask for the
    direction gate the no-server context defines."""
    return (
        "[YOUK] This looks like a larger change. Before editing, run the direction gate: "
        "what you will do, the assumption that would make it wrong, and the simpler version. "
        "If you cannot name the last two, ask the user one question first."
    )


def build_route_missing_warning() -> str:
    """Warning injected when M+ signals are detected but route_task hasn't run."""
    return (
        "[YOUK] M+ signals detected — route_task has not run this session. "
        "Run /build before implementing: route_task → challenge → nfr_check → "
        "check_nfr_gate → check_challenge_gate → dev-loop."
    )


# ── M+ write gate (CIR-150 item 4 / CIR-151) ───────────────────────────────────
#
# Everything above this point is advisory only — it injects warning text into a
# prompt that the model can read, agree with, and still ignore under time pressure.
# CIR-150 named this as the root cause of skill_invocation_rate never once reaching
# its 50% floor: there was no PreToolUse hook on Edit/Write, so nothing at the tool
# boundary could actually say no. This section is the hard backstop: pre_tool_use.py
# calls check_m_plus_write_gate() for every Edit/Write and denies the call outright
# when it returns non-None.
#
# Path note: route_task (server.py) writes its flag to the SLUG-SCOPED path
# state/sessions/{slug}/route-task-ran.json — this is an enforced isolation
# contract (tests/integration/test_l7_isolation.py asserts the flat
# state/route-task-ran.json must never be written). This gate reads that same
# slug-scoped path, as do route_task_ran_this_session() and
# routing_ran_for_task() above, and session.py's/compaction.py's equivalents.

def _session_open_mtime(root: Path, slug: str) -> float | None:
    """mtime of this session's open marker, or None if it doesn't exist."""
    open_file = root / "state" / "sessions" / slug / "open.json"
    if open_file.exists():
        return open_file.stat().st_mtime
    return None


def _entries_written_this_session(flag_file: Path, session_open_mtime: float | None) -> list[dict]:
    """Load a gate-flag JSON array, scoped to entries written during the current
    session (same session-boundary contract as route_task_ran_this_session:
    mtime-after-session-open when open.json exists, same-calendar-day fallback
    otherwise)."""
    if not flag_file.exists():
        return []
    try:
        raw = json.loads(flag_file.read_text())
        entries = raw if isinstance(raw, list) else [raw]
    except Exception:
        return []
    if session_open_mtime is not None:
        if flag_file.stat().st_mtime < session_open_mtime:
            return []
        return entries
    import datetime as _dt
    flag_day = _dt.date.fromtimestamp(flag_file.stat().st_mtime)
    if flag_day != _dt.date.today():
        return []
    return entries


def latest_routed_size_this_session(root: Path, slug: str) -> str | None:
    """Most recent task size route_task recorded for this session+slug, or None
    if route_task has not run this session. Reads the slug-scoped flag file
    route_task itself writes (state/sessions/{slug}/route-task-ran.json)."""
    flag_file = root / "state" / "sessions" / slug / "route-task-ran.json"
    entries = _entries_written_this_session(flag_file, _session_open_mtime(root, slug))
    slug_entries = [e for e in entries if e.get("slug") == slug]
    if not slug_entries:
        return None
    return slug_entries[-1].get("size")


def session_has_logged_skill(root: Path, slug: str) -> bool:
    """True when log_skill_invocation() has recorded at least one capability skill
    this session (state/sessions/{slug}/skills-invoked.jsonl, same session-boundary
    contract as the other gate-flag readers in this module)."""
    log_file = root / "state" / "sessions" / slug / "skills-invoked.jsonl"
    if not log_file.exists():
        return False
    try:
        lines = [ln for ln in log_file.read_text().splitlines() if ln.strip()]
    except Exception:
        return False
    if not lines:
        return False
    open_mtime = _session_open_mtime(root, slug)
    if open_mtime is None:
        import datetime as _dt
        flag_day = _dt.date.fromtimestamp(log_file.stat().st_mtime)
        return flag_day == _dt.date.today()
    for ln in lines:
        try:
            entry = json.loads(ln)
        except Exception:
            continue
        if entry.get("ts", 0) >= open_mtime:
            return True
    return False


def kill_criterion_triggered(root: Path) -> bool:
    """True when the skill_invocation_rate kill_criterion has fired — written by
    health.py's _compute_improvement_velocity when the metric has stayed below
    its 50% floor for 4 consecutive weeks. See state/kill-criterion-triggered.json."""
    flag = root / "state" / "kill-criterion-triggered.json"
    if not flag.exists():
        return False
    try:
        return bool(json.loads(flag.read_text()).get("triggered"))
    except Exception:
        return False


def check_m_plus_write_gate(root: Path, slug: str) -> dict | None:
    """
    Decide whether an Edit/Write tool call should be denied at the PreToolUse
    boundary. Returns None to allow the call through unchanged, or
    {"reason": str, "message": str} to deny it.

    Two independent block conditions (CIR-150 item 4):

    1. route_task recorded this session's task as M/L/XL, but no capability
       skill has been logged since — routing happened, the mandated skill
       chain after it (challenge/nfr_check/dev-loop per /build) did not.

    2. kill_criterion has fired (see kill_criterion_triggered): the
       advisory-nudge mechanism already had its stated 4-consecutive-week
       grace period and failed. Once fired, the free pass every session
       normally gets for tasks route_task was never called on is revoked —
       any Edit/Write requires route_task to have run this session,
       regardless of what size it reports.
    """
    routed_size = latest_routed_size_this_session(root, slug)

    if routed_size is None and kill_criterion_triggered(root):
        return {
            "reason": "kill_criterion",
            "message": (
                "[YOUK] kill_criterion fired — skill_invocation_rate stayed below "
                "50% for 4 consecutive weeks (state/kill-criterion-triggered.json). "
                "The advisory-nudge gate already had its stated grace period and "
                "failed, so the routing-optional free pass is revoked: every "
                "Edit/Write this session now requires route_task to have run "
                "first, regardless of task size. Call route_task, then retry."
            ),
        }

    if routed_size not in ("M", "L", "XL"):
        return None
    if session_has_logged_skill(root, slug):
        return None
    return {
        "reason": "route_task_without_skill",
        "message": (
            f"[YOUK] route_task recorded this session's task as size {routed_size}, "
            "but no capability skill has been logged since "
            "(skills-invoked.jsonl is empty this session). Call route_to_skill for "
            "the required chain (challenge → nfr_check → dev-loop, per /build) "
            "before editing or writing files."
        ),
    }


# External-signal markers — pasted bot/CI/tool output implying required
# follow-up work, phrased as a report rather than an imperative request.
# detect_task_size's _BUILD_SIGNALS list only matches first-person asks
# ("let's add", "can you build") — a pasted Codecov comment, CI failure log,
# traceback, or review-bot output contains none of those phrases and was
# silently missing route_task's gate entirely. See feedback-skill-gaps.md
# (canopy project, 2026-09-02): a Codecov patch-coverage comment triggered
# real code changes with no route_task call and no nudge, because nothing
# here recognized report-shaped inbound content as task-shaped input.
_EXTERNAL_SIGNAL_MARKERS = [
    "codecov", "patch coverage", "coverage report",
    "traceback (most recent call last)", "stack trace",
    "build failed", "ci failed", "pipeline failed", "workflow failed",
    "lint error", "type error", "security alert", "vulnerability found",
    "dependabot", "sentry", "exception:", "error:", "failed:",
]


def detect_external_signal(prompt: str) -> bool:
    """Detect pasted bot/CI/tool output that implies required follow-up work,
    even though it contains no imperative build phrase for detect_task_size
    to match. Deliberately marker-based rather than length/shape heuristics —
    a short "tests failed" message deserves the same gate as a long log dump.
    """
    lower = prompt.lower()
    if lower.strip().startswith("/"):
        return False
    return any(marker in lower for marker in _EXTERNAL_SIGNAL_MARKERS)


def build_external_signal_warning() -> str:
    """Warning injected when pasted external/diagnostic content is detected
    but route_task hasn't run — distinct wording from build_route_missing_warning
    so the nudge honestly reflects what actually triggered it."""
    return (
        "[YOUK] External signal detected (bot/CI/report output) — this looks like "
        "content that implies follow-up work, not just information. route_task has "
        "not run this session. Call route_task before making changes, even if this "
        "isn't phrased as a build request."
    )

# Session-end signals — natural phrases that close a work block
_SESSION_END_SIGNALS = [
    "ok thanks", "that's all", "that's all for now", "looks good", "we're done",
    "we're done here", "let's call it", "alright", "perfect", "good enough",
    "that'll do", "that'll do it", "wrap it up", "let's wrap", "we can stop here",
    "nothing else", "i think we're good", "ship it", "commit it", "done for now",
    "done for today", "calling it", "calling it a day", "that's it for today",
    "ok done", "all done", "all good", "that works", "looks great", "nice",
]

# NFR check already ran — track via state file
_NFR_STATE_FILE = "state/nfr-check-ran.json"


def detect_task_size(prompt: str, signals: list[str] | None = None) -> str | None:
    """
    Detect if the prompt implies an M+ task that needs /build routing.
    Returns 'M' if detected, None if not clearly M+.
    Deliberately conservative — false positives are more annoying than misses.
    Exception: short prompts containing explicit BUILD_SIGNALS still trigger
    ("build page", "add auth") — length filter was blocking valid M+ detection.

    signals: optional list of M/L/XL signals from routes.yaml. Defaults to
    _BUILD_SIGNALS when None (backward-compatible for existing callers).
    """
    active_signals = signals if signals is not None else _BUILD_SIGNALS
    lower = prompt.lower().strip()
    # Skip explicit slash commands — user is already routing
    if lower.startswith("/"):
        return None
    # Check build signals first — short prompts with clear signals should fire
    if any(sig in lower for sig in active_signals):
        # Skip if clearly a question even with a build word
        if lower.startswith(("what", "why", "how", "where", "when", "which", "does", "is ", "are ")):
            return None
        return "M"
    # Skip very short prompts with no build signal — not enough signal
    if len(lower) < 15:
        return None
    # Skip prompts that are clearly questions or clarifications
    if lower.startswith(("what", "why", "how", "where", "when", "which", "does", "is ", "are ")):
        return None
    return None


def detect_session_end(prompt: str) -> bool:
    """
    Detect if the prompt signals the user is wrapping up for the day.
    Returns True only on clear session-closing phrases.
    """
    lower = prompt.lower().strip()
    # Must be short — long messages aren't session-close signals
    if len(lower) > 60:
        return False
    return any(sig in lower for sig in _SESSION_END_SIGNALS)


def nfr_check_ran_this_session(root: Path, slug: str) -> bool:
    """Check whether NFR check has already run for this session+slug."""
    state_file = root / _NFR_STATE_FILE
    if not state_file.exists():
        return False
    try:
        data = json.loads(state_file.read_text())
        return data.get("slug") == slug
    except Exception:
        return False


def routing_ran_for_task(root: Path, slug: str, task_hash: str) -> bool:
    """
    Check whether route_task was called for this specific task this session.
    Returns False if route_task was never called, or was called for different tasks only.
    Uses the array format written by server.py's route_task wrapper, at the
    slug-scoped path it actually writes — the flat path is guaranteed empty by
    the L7 isolation contract.
    """
    flag_file = root / "state" / "sessions" / slug / "route-task-ran.json"
    if not flag_file.exists():
        return False
    try:
        raw = json.loads(flag_file.read_text())
        entries = raw if isinstance(raw, list) else [raw]
        return any(
            e.get("slug") == slug and e.get("task_hash") == task_hash
            for e in entries
        )
    except Exception:
        return False


def load_session_health(root: Path) -> dict:
    """
    Load a minimal health signal from improvement-metrics.json.
    Returns {org_score, gaps_last30, close_cluster_rate} or empty dict.
    """
    metrics_file = root / "state" / "improvement-metrics.json"
    if not metrics_file.exists():
        return {}
    try:
        data = json.loads(metrics_file.read_text())
        history = data.get("history", [])
        if not history:
            return {}
        latest = history[-1]
        return {
            "org_score": latest.get("org_score", 0),
            "gaps_last30": latest.get("gaps_last30", 0),
            "close_cluster_rate": latest.get("close_cluster_rate", 0),
        }
    except Exception:
        return {}


def build_build_nudge(prompt: str) -> str:
    """
    Directive injected when an M+ task is detected without explicit /build.
    Phrased as an instruction to Claude, not a suggestion to the user.
    """
    return (
        "[YOUK DIRECTIVE] M+ task detected. Run /build routing NOW before responding: "
        "challenge → nfr_check → check_nfr_gate → dev-loop. "
        "Do not ask the user — execute the sequence immediately, then continue."
    )


def build_session_end_nudge() -> str:
    """
    Directive injected when a session-end signal is detected.
    Phrased as an instruction to Claude, not a suggestion to the user.
    """
    return (
        "[YOUK DIRECTIVE] Session-end detected. Run /done NOW: "
        "code-review → verify → humanize → learn → session_end(close_cluster=True). "
        "Do not ask the user — execute immediately."
    )


def build_health_nudge(health: dict) -> str | None:
    """
    Return a one-line ambient health signal if something is materially wrong.
    Returns None if health is nominal or empty — silence is the right signal when things are fine.
    """
    if not health:
        return None
    score = health.get("org_score", 0)
    gaps = health.get("gaps_last30", 0)
    close_rate = health.get("close_cluster_rate", 0)

    if score < 5.0:
        return f"[YOUK HEALTH] org_score {score:.1f}/10 — run /improve to address {gaps} open gaps."
    if gaps > 20 and close_rate < 0.4:
        return (
            f"[YOUK HEALTH] {gaps} recurring gaps, {close_rate:.0%} session close rate. "
            "Type /done at session end — it's the primary driver of compounding."
        )
    return None


# ── Correction capture ───────────────────────────────────────────────────────
#
# Correction phrases: natural language the developer uses when the model stopped
# short of the real answer. Every instance is a labeled training signal — the
# model produced a response the developer found incomplete or wrong, and pushed.
# Captured in knowledge/corrections.jsonl (gitignored, personal data).

_CORRECTION_PHRASES = PUSHBACK_PHRASES  # one definition: servers/shared/phrases.py

_CORRECTIONS_FILE = "knowledge/corrections.jsonl"
_CORRECTIONS_CAP = 200


_is_correction = is_pushback


def _extract_prior_assistant_turn(transcript_path: str) -> str:
    """
    Extract the last 200 chars of the most recent assistant message from transcript.
    Returns empty string if transcript is unreadable or no assistant turn exists.
    """
    if not transcript_path:
        return ""
    try:
        lines = Path(transcript_path).read_text(
            encoding="utf-8", errors="ignore"
        ).splitlines()
        for line in reversed(lines):
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                msg = entry.get("message", {})
                if msg.get("role") != "assistant":
                    continue
                content = msg.get("content", "")
                if isinstance(content, list):
                    # Extract text blocks only
                    text = " ".join(
                        b.get("text", "") for b in content
                        if isinstance(b, dict) and b.get("type") == "text"
                    )
                elif isinstance(content, str):
                    text = content
                else:
                    continue
                if text.strip():
                    return text.strip()[-200:]
            except (json.JSONDecodeError, KeyError):
                continue
    except Exception:
        pass
    return ""


def capture_correction(
    root: Path,
    prompt: str,
    transcript_path: str,
    session_id: str,
) -> None:
    """
    Write a correction event to knowledge/corrections.jsonl.
    Called when the incoming user prompt is detected as a correction.
    Rolling cap: oldest entries dropped when file exceeds _CORRECTIONS_CAP lines.
    """
    import time
    corrections_file = root / _CORRECTIONS_FILE
    try:
        corrections_file.parent.mkdir(parents=True, exist_ok=True)
        prior_excerpt = _extract_prior_assistant_turn(transcript_path)
        entry = json.dumps({
            "ts": time.time(),
            "session_id": session_id,
            "correction_text": prompt[:300],
            "prior_assistant_excerpt": prior_excerpt,
            "phrase_matched": next(
                (p for p in _CORRECTION_PHRASES if p in prompt.lower()[:80]),
                "",
            ),
        })
        # Rolling cap: read existing, drop oldest if at cap
        existing: list[str] = []
        if corrections_file.exists():
            existing = [
                ln for ln in corrections_file.read_text().splitlines() if ln.strip()
            ]
        if len(existing) >= _CORRECTIONS_CAP:
            existing = existing[-(  _CORRECTIONS_CAP - 1):]
        existing.append(entry)
        corrections_file.write_text("\n".join(existing) + "\n")
    except Exception:
        pass  # never surface hook errors to the user


_VOICE_CORPUS_FILE = "knowledge/voice-corpus.jsonl"
# Minimum character length to bother capturing — skips "ok", slash-commands, one-word replies.
_VOICE_MIN_LEN = 30
# Slash-command prefix — skip these entirely.
_SLASH_PREFIX = "/"


def capture_voice_sample(
    root: Path,
    text: str,
    slug: str,
    register: str = "chat",
) -> None:
    """Append a voice sample to knowledge/voice-corpus.jsonl.

    Skips texts below _VOICE_MIN_LEN or starting with a slash (commands).
    Silent-fail: hook errors must never surface to the user.
    Corpus file is gitignored (personal data, machine-local only).
    """
    import time
    if len(text) < _VOICE_MIN_LEN or text.lstrip().startswith(_SLASH_PREFIX):
        return
    corpus_file = root / _VOICE_CORPUS_FILE
    try:
        corpus_file.parent.mkdir(parents=True, exist_ok=True)
        entry = json.dumps({
            "ts": time.time(),
            "slug": slug,
            "register": register,
            "text": text[:2000],  # cap per entry; full text for short messages
        })
        with corpus_file.open("a", encoding="utf-8") as f:
            f.write(entry + "\n")
    except Exception:
        pass  # never surface hook errors to the user


def load_correction_patterns(root: Path, top_n: int = 3) -> list[dict]:
    """
    Read corrections.jsonl and return top N phrase patterns by frequency.
    Used to personalize the generation frame when enough corrections exist.
    Returns [] when file absent or fewer than 5 entries (cold start).
    """
    corrections_file = root / _CORRECTIONS_FILE
    if not corrections_file.exists():
        return []
    try:
        lines = [
            json.loads(ln)
            for ln in corrections_file.read_text().splitlines()
            if ln.strip()
        ]
    except Exception:
        return []
    if len(lines) < 5:
        return []
    counts: dict[str, int] = {}
    for entry in lines:
        phrase = entry.get("phrase_matched", "")
        if phrase:
            counts[phrase] = counts.get(phrase, 0) + 1
    sorted_phrases = sorted(counts.items(), key=lambda x: -x[1])
    return [{"pattern": p, "count": c} for p, c in sorted_phrases[:top_n]]


# ── Generation frame ──────────────────────────────────────────────────────────
#
# Injected BEFORE [YOUK BRIEF] on every substantive prompt.
# Purpose: shift the model's generation attractor from "approval-seeking"
# toward "completeness" BEFORE the first token of the response is generated.
# Generic frame used until corrections.jsonl has ≥5 entries.
# Personalized frame built from top correction patterns after that.

_GENERIC_GENERATION_FRAME = (
    "[GENERATION FRAME]\n"
    "This developer pushes until the real answer surfaces. "
    "The first response will be challenged. "
    "Say the uncomfortable thing now rather than after being asked three times. "
    "If the honest answer contradicts the current direction, say so immediately. "
    "Stopping at 'defensible' will be caught.\n"
    "[/GENERATION FRAME]"
)

# Prompts where the generation frame must NOT fire:
# slash commands, very short responses, file reads, one-word replies
_FRAME_SKIP_PREFIXES = ("/", "yes", "no", "ok", "okay", "sure", "done")
_FRAME_MIN_LEN = 20


def build_generation_frame(root: Path) -> str:
    """
    Return the generation frame string to inject before [YOUK BRIEF].
    Personalized when corrections.jsonl has ≥5 entries, generic otherwise.
    Returns empty string when the prompt should be skipped.
    """
    patterns = load_correction_patterns(root)
    if not patterns:
        return _GENERIC_GENERATION_FRAME

    # Personalized: top pattern drives the specific callout
    top = patterns[0]["pattern"]
    count = patterns[0]["count"]
    frame_lines = [
        "[GENERATION FRAME]",
        f"This developer has corrected '{top}' {count} times. "
        "The pattern: the model stopped short of the real answer. "
        "Say the uncomfortable thing now. "
        "If the honest answer contradicts the current direction, say so immediately. "
        "Stopping at 'defensible' will be caught.",
    ]
    if len(patterns) > 1:
        others = ", ".join(f"'{p['pattern']}'" for p in patterns[1:])
        frame_lines.append(f"Also recurring: {others}.")
    frame_lines.append("[/GENERATION FRAME]")
    return "\n".join(frame_lines)


def should_inject_frame(prompt: str) -> bool:
    """Return True if this prompt warrants a generation frame injection."""
    stripped = prompt.strip().lower()
    if len(stripped) < _FRAME_MIN_LEN:
        return False
    if any(stripped.startswith(p) for p in _FRAME_SKIP_PREFIXES):
        return False
    return True


# ── Session-10 experiment marker ──────────────────────────────────────────────
#
# Written at session start when the generation frame experiment begins.
# At session 65 (current=55, +10), youk auto-runs the measurement:
#   - compute correction rate from transcripts
#   - compare to baseline
#   - surface findings + Phase 3 decision gate
#
# Marker file: state/generation-frame-experiment.json
# {started_at_session: N, trigger_at_session: N+10, baseline_corrections_per_session: float}

_EXPERIMENT_FILE = "state/generation-frame-experiment.json"
_EXPERIMENT_TRIGGER_SESSIONS = 10


def load_experiment_state(root: Path) -> dict:
    """Load the generation frame experiment state. Returns {} if not started."""
    f = root / _EXPERIMENT_FILE
    if not f.exists():
        return {}
    try:
        return json.loads(f.read_text())
    except Exception:
        return {}


def init_experiment_if_needed(root: Path, current_session: int) -> None:
    """
    Write experiment marker on the first session after generation frame is added.
    Idempotent — does nothing if already initialized.
    """
    f = root / _EXPERIMENT_FILE
    if f.exists():
        return
    try:
        data = {
            "started_at_session": current_session,
            "trigger_at_session": current_session + _EXPERIMENT_TRIGGER_SESSIONS,
            "baseline_corrections_per_session": None,  # computed on first run
            "started_at": __import__("datetime").datetime.utcnow().isoformat(),
        }
        f.write_text(json.dumps(data, indent=2))
    except Exception:
        pass


def experiment_trigger_due(root: Path, current_session: int) -> bool:
    """Return True when the current session has reached the measurement trigger."""
    state = load_experiment_state(root)
    if not state:
        return False
    trigger = state.get("trigger_at_session")
    if trigger is None:
        return False
    return current_session >= trigger


def build_experiment_trigger_nudge(root: Path, current_session: int) -> str:
    """
    Directive injected when the session-10 measurement is due.
    Tells Claude to run the measurement analysis autonomously.
    """
    state = load_experiment_state(root)
    started = state.get("started_at_session", "?")
    return (
        f"[YOUK EXPERIMENT] Generation frame experiment: session {current_session} "
        f"(started session {started}, trigger session {state.get('trigger_at_session', '?')}). "
        "Run correction rate measurement NOW: "
        "read knowledge/corrections.jsonl, compute corrections per session, "
        "compare against baseline in state/generation-frame-experiment.json, "
        "surface findings + Phase 3 decision (Outcome A/B/C). "
        "Do not wait for user to ask — this fires automatically."
    )


# ── Pre-destructive-command checkpoint ─────────────────────────────────────────
# The problem this closes: a mid-merge `git checkout <ref> -- .` clobbered in-progress
# conflict resolution this session, and `git stash` — the obvious recovery tool — failed
# ("could not write index") specifically because a merge was active, the exact moment a
# safety net matters most. Recovery took several manual diagnostic steps. This makes the
# safety net automatic and independent of the operator noticing the risk in advance:
# every Bash call is inspected BEFORE execution, and a restorable checkpoint is written
# whenever the command matches a destructive pattern — silently, non-blocking, and using
# `git diff` rather than `git stash` specifically because diff works correctly mid-merge
# and mid-conflict, which is exactly when stash does not.

_DESTRUCTIVE_COMMAND_PATTERNS = [
    r"\brm\s+-[a-z]*r[a-z]*f",       # rm -rf, rm -fr, rm -r -f, etc.
    r"\brm\s+-[a-z]*f[a-z]*r",
    r"\bgit\s+reset\s+--hard",
    r"\bgit\s+clean\s+-[a-z]*f",     # git clean -f, -fd, -fdx
    r"\bgit\s+checkout\s+\S+\s+--\s+",  # git checkout <ref> -- <path...> (overwrites paths)
    r"\bgit\s+checkout\s+\.\s*$",
    r"\bgit\s+restore\s+",
    r"\bgit\s+branch\s+-D\b",
    r"\bgit\s+push\b.*--force(?!-with-lease)",
    r"\bgit\s+stash\s+drop\b",
    r"\bgit\s+stash\s+clear\b",
    r"\bgit\s+merge\s+--abort\b",
    r"\bgit\s+rebase\s+--abort\b",
]


def is_destructive_command(command: str) -> bool:
    """True if `command` matches a pattern that can silently discard uncommitted work."""
    return any(
        __import__("re").search(p, command, __import__("re").IGNORECASE)
        for p in _DESTRUCTIVE_COMMAND_PATTERNS
    )


def _run_git(args: list[str], cwd: str) -> tuple[int, str]:
    """Run a git command, return (returncode, stdout). Never raises."""
    try:
        import subprocess
        result = subprocess.run(
            ["git", *args], cwd=cwd, capture_output=True, text=True, timeout=10,
        )
        return result.returncode, result.stdout
    except Exception:
        return 1, ""


def write_pre_destructive_checkpoint(cwd: str, command: str) -> str | None:
    """Write a restorable checkpoint of the current git working tree before a
    destructive command runs. Stored under <repo>/.git/youk-checkpoints/ — inside
    .git so it is never committed, and repo-scoped so unrelated projects never collide.

    Uses `git diff HEAD` (not `git stash`) because diff succeeds during an active
    merge/conflict — stash does not, and that is precisely the moment this exists to
    protect. Silent-fail throughout: a checkpoint that can't be written must never
    block or alter the command it was trying to protect against.

    Returns the checkpoint id (timestamp) on success, None if not in a git repo or
    on any failure (nothing to protect, or protection itself failed — either way the
    real command must still proceed unaffected).
    """
    try:
        rc, git_dir = _run_git(["rev-parse", "--git-dir"], cwd)
        if rc != 0:
            return None  # not a git repo — nothing to checkpoint
        # --git-dir is commonly relative ("./.git") — it is relative to `cwd` (the
        # target repo), NOT to this hook process's own working directory, which may
        # be anywhere. Anchoring it wrong means the checkpoint silently lands under
        # the wrong directory instead of the repo it's meant to protect.
        git_dir_path = Path(git_dir.strip())
        if not git_dir_path.is_absolute():
            git_dir_path = Path(cwd) / git_dir_path
        git_dir = str(git_dir_path)

        rc, branch = _run_git(["rev-parse", "--abbrev-ref", "HEAD"], cwd)
        branch = branch.strip() if rc == 0 else "unknown"
        rc, head_sha = _run_git(["rev-parse", "HEAD"], cwd)
        head_sha = head_sha.strip() if rc == 0 else ""
        if not head_sha:
            return None  # unborn branch / no commits yet — no baseline to restore to

        rc, diff = _run_git(["diff", "HEAD"], cwd)
        diff = diff if rc == 0 else ""
        rc, status = _run_git(["status", "--porcelain"], cwd)
        untracked = [
            line[3:] for line in (status.splitlines() if rc == 0 else [])
            if line.startswith("??")
        ]

        if not diff and not untracked:
            return None  # working tree already clean — nothing this command could destroy

        checkpoints_dir = Path(git_dir) / "youk-checkpoints"
        checkpoints_dir.mkdir(parents=True, exist_ok=True)

        import time
        # Second-level precision alone collides on rapid consecutive destructive
        # commands (each overwriting the previous checkpoint) — a microsecond suffix
        # keeps ids sortable by time while guaranteeing uniqueness.
        _now = time.time()
        _micros = int((_now % 1) * 1_000_000)
        checkpoint_id = time.strftime("%Y%m%dT%H%M%S", time.gmtime(_now)) + f".{_micros:06d}Z"
        entry_dir = checkpoints_dir / checkpoint_id
        entry_dir.mkdir(parents=True, exist_ok=True)

        if diff:
            (entry_dir / "working_tree.patch").write_text(diff)

        for path in untracked:
            src = Path(cwd) / path
            if src.is_file():
                try:
                    dst = entry_dir / "untracked" / path
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    dst.write_bytes(src.read_bytes())
                except Exception:
                    continue

        merge_head = Path(git_dir) / "MERGE_HEAD"
        manifest = {
            "id": checkpoint_id,
            "cwd": cwd,
            "branch": branch,
            "head_sha": head_sha,
            "merge_in_progress": merge_head.exists(),
            "triggering_command": command[:300],
            "has_patch": bool(diff),
            "untracked_files": untracked,
        }
        (entry_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))

        # Rolling cap: keep the most recent 20 checkpoints per repo.
        all_entries = sorted(
            (d for d in checkpoints_dir.iterdir() if d.is_dir()),
            key=lambda d: d.name,
        )
        for old in all_entries[:-20]:
            import shutil
            shutil.rmtree(old, ignore_errors=True)

        return checkpoint_id
    except Exception:
        return None


# ── Output helpers ────────────────────────────────────────────────────────────

def ok(system_message: str = "", additional_context: str = "") -> None:
    """Emit a successful hook response and exit 0.

    additional_context's hookEventName is hardcoded to "UserPromptSubmit"
    because that is this helper's only caller for that field (user_prompt_
    submit.py) -- Codex's documented UserPromptSubmit response shape
    (developers.openai.com/codex/hooks, CIR-155) includes hookEventName in
    the envelope; Claude Code's hook already tolerates it being present.
    """
    out: dict = {"continue": True}
    if system_message:
        out["systemMessage"] = system_message
    if additional_context:
        out["hookSpecificOutput"] = {
            "hookEventName": "UserPromptSubmit",
            "additionalContext": additional_context,
        }
    print(json.dumps(out))
    sys.exit(0)


def ok_no_output() -> None:
    """Emit minimal approval with no injected content."""
    print(json.dumps({"continue": True}))
    sys.exit(0)


def deny(reason: str) -> None:
    """Emit a PreToolUse deny decision and exit 0.

    continue=True (Claude Code keeps the session running, e.g. to call
    route_task and retry) with hookSpecificOutput.permissionDecision="deny"
    (only this specific tool call is blocked) — deliberately not exit code 2 /
    continue=False, which would halt the whole turn rather than let the model
    correct course.
    """
    out = {
        "continue": True,
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "deny",
            "permissionDecisionReason": reason,
        },
    }
    print(json.dumps(out))
    sys.exit(0)


def read_stdin() -> dict:
    """Read and parse JSON from stdin. Returns {} on failure (never raises)."""
    try:
        return json.loads(sys.stdin.read())
    except Exception:
        return {}
