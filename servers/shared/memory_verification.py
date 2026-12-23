"""Verified memory (S21): check contracts and learned patterns against what happened later.

A note that is wrong from the start, or that drifts, keeps being read and trusted (Anthropic,
agent-memory post, 2026-11-06). Nothing re-checked youk's contracts or patterns once written. This
module keeps one verification row per entry and a consolidation pass that updates it from the
ledger. It runs only as an explicit command (scripts/consolidate_memory.py), never at session
start, and uses the ledger and corrections log only: no model reads transcripts (ADR-011).

Store: state/memory-verification.jsonl, append-only, the last row per id wins. A row:
  id            "c-<hash>" for a project contract line, the pattern id for a global pattern
  kind          "contract" | "pattern"
  slug          the project (contracts only)
  text          the entry as it reads now
  verified_by   "gate" (a guard block enforced it), "owner" (confirmed by hand), "test" (an
                externally verified pattern) or "none"
  last_confirmed, first_seen   ISO times; first_seen is the first pass that saw the entry
  restored_at   when the owner last restored it; the unconfirmed list counts sessions from the latest of
                first_seen, last_confirmed and restored_at
  status        "active" | "flagged" (a later correction overlaps it; still loads, needs a look)
                | "demoted" (by the owner only; no longer loaded, restorable)
  flags         [{ts, correction, overlap}] the corrections that overlapped it

The shipped default contracts are never tracked here: they are the floor every install keeps.
Stdlib plus jsonl_lock only, so the hooks' contract loaders can read demoted ids cheaply.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import defaultdict
from datetime import UTC, datetime
from pathlib import Path

from jsonl_lock import locked_jsonl_append, locked_jsonl_read_all

STORE = Path("state") / "memory-verification.jsonl"
DEFAULT_SESSIONS = 20
OVERLAP_MIN = 0.5      # shared content words / the shorter entry's content words
SHARED_MIN = 2         # and at least this many shared words, so one common word never matches
_WORD = re.compile(r"[a-z][a-z0-9_-]{2,}")
_STOP = frozenset("""the and for with that this from into when then than not are was were have has
had but you your our their them they its it's use using used never always every each any all
should must can could would will just only also like make sure before after about over under
more less very same other some what which who how why where there here been being does did done
don't doesn't isn't aren't""".split())


def _now() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def words(text: str) -> set[str]:
    return {w for w in _WORD.findall(text.lower()) if w not in _STOP}


def overlap(a: str, b: str) -> float:
    wa, wb = words(a), words(b)
    shared = wa & wb
    if len(shared) < SHARED_MIN or not wa or not wb:
        return 0.0
    return len(shared) / min(len(wa), len(wb))


def contract_id(slug: str, line: str) -> str:
    return "c-" + hashlib.sha256(f"{slug}\n{' '.join(line.split())}".encode()).hexdigest()[:16]


def load(root: Path) -> dict[str, dict]:
    """The current row per id."""
    rows = locked_jsonl_read_all(Path(root) / STORE)
    return {r["id"]: r for r in rows if r.get("id")}


def demoted_ids(root: Path) -> set[str]:
    """Ids the always-on loaders leave out. Never raises: no store means nothing is demoted."""
    try:
        return {i for i, r in load(root).items() if r.get("status") == "demoted"}
    except Exception:
        return set()


# ── what exists now ────────────────────────────────────────────────────────────

def _contract_lines(root: Path) -> list[dict]:
    from contracts import project_contracts  # late: contracts imports this module
    out = []
    projects = Path(root) / "knowledge" / "projects"
    for d in sorted(projects.iterdir()) if projects.is_dir() else []:
        for line in project_contracts(root, d.name, include_demoted=True):
            out.append({"id": contract_id(d.name, line), "kind": "contract", "slug": d.name, "text": line})
    return out


def _patterns(root: Path) -> list[dict]:
    from contracts import effective_patterns
    store = Path(root) / "state" / "global-patterns.jsonl"
    rows = effective_patterns(locked_jsonl_read_all(store)) if store.exists() else []
    out = []
    for r in rows:
        if r.get("id") and r.get("statement"):
            out.append({"id": r["id"], "kind": "pattern", "slug": "", "text": r["statement"],
                        "_created": str(r.get("created_at") or ""),
                        "_test": r.get("evidence_level") == "externally_verified",
                        "_confirmed_at": r.get("updated_at") if int(r.get("confirmed_count") or 0) else ""})
    return out


# ── what happened since ────────────────────────────────────────────────────────

def _ledger(root: Path) -> tuple[dict[str, list[str]], dict[str, list[tuple[str, str]]], dict[str, str]]:
    """(session start times per slug, gate blocks [(ts, rule)] per slug, hashed session -> slug)."""
    from events import read_events
    starts: dict[str, list[str]] = defaultdict(list)
    blocks: dict[str, list[tuple[str, str]]] = defaultdict(list)
    session_slug: dict[str, str] = {}
    base = Path(root) / "state" / "events"
    for d in sorted(base.iterdir()) if base.is_dir() else []:
        for e in read_events(root, d.name, kinds={"session", "gate"}):
            if e.get("kind") == "session" and str(e.get("name", "")).startswith("start"):
                starts[d.name].append(e["ts"])
                if e.get("session"):
                    session_slug[e["session"]] = d.name
            elif e.get("kind") == "gate" and e.get("status") == "block" and e["name"].startswith("contract."):
                blocks[d.name].append((e["ts"], e["name"].removeprefix("contract.")))
    return starts, blocks, session_slug


def _corrections(root: Path, session_slug: dict[str, str]) -> list[dict]:
    from events import hash_identifier
    path = Path(root) / "knowledge" / "corrections.jsonl"
    out = []
    for r in locked_jsonl_read_all(path) if path.exists() else []:
        text = str(r.get("correction_text") or "").strip()
        if not text or not isinstance(r.get("ts"), (int, float)):
            continue
        ts = datetime.fromtimestamp(r["ts"], UTC).isoformat(timespec="seconds")
        out.append({"ts": ts, "text": text,
                    "slug": session_slug.get(hash_identifier(str(r.get("session_id") or "")), "")})
    return out


# ── the pass ───────────────────────────────────────────────────────────────────

def _reference(row: dict) -> str:
    """The time an entry's evidence is counted from: first seen, last confirmed or restored."""
    return max(row.get("first_seen") or "", row.get("last_confirmed") or "", row.get("restored_at") or "")


def consolidate(root: Path, sessions: int = DEFAULT_SESSIONS, now: str | None = None,
                apply: bool = False) -> dict:
    """Update every entry's verification row from the ledger. Returns a report; writes the
    changed rows only when apply is True."""
    from contract_guard import RULES
    now = now or _now()
    old = load(root)
    starts, blocks, session_slug = _ledger(root)
    corrections = _corrections(root, session_slug)
    report = {"entries": 0, "new": 0, "confirmed": [], "flagged": [], "unconfirmed": [], "restored": [],
              "texts": {}, "sessions_threshold": sessions, "applied": apply}
    changed = []
    for entry in _contract_lines(root) + _patterns(root):
        report["entries"] += 1
        prev = old.get(entry["id"])
        # A contract line carries no date, so it is first seen by the first pass and only later
        # corrections count against it (the correction that created it never does). A pattern
        # has created_at.
        row = dict(prev) if prev else {"id": entry["id"], "kind": entry["kind"], "slug": entry["slug"],
                                       "verified_by": "none", "last_confirmed": "",
                                       "first_seen": entry.get("_created") or now,
                                       "status": "active", "flags": []}
        if prev is None:
            report["new"] += 1
        row["text"] = entry["text"]
        since = _reference(row)

        # confirmed: a guard block whose rule says the same thing, a confirmed or tested pattern
        evidence = []
        for slug, events in blocks.items():
            if entry["kind"] == "contract" and slug != entry["slug"]:
                continue
            for ts, rule in events:
                if ts > since and rule in RULES and overlap(RULES[rule][0], entry["text"]) >= OVERLAP_MIN:
                    evidence.append((ts, "gate"))
        if entry.get("_confirmed_at") and entry["_confirmed_at"] > since:
            evidence.append((entry["_confirmed_at"], "test" if entry.get("_test") else "owner"))
        if evidence:
            ts, by = max(evidence)
            row.update(last_confirmed=ts, verified_by=by)
            if row["status"] == "demoted":
                row["status"] = "active"
                report["restored"].append(entry["id"])
            report["confirmed"].append(entry["id"])

        # flagged: a correction after the entry was first seen, in its project, saying the same
        # thing. Either the entry is wrong, or it was not followed; the owner decides which.
        known = {f["ts"] for f in row["flags"]}
        for c in corrections:
            if c["ts"] <= row["first_seen"] or c["ts"] in known:
                continue
            if entry["kind"] == "contract" and c["slug"] != entry["slug"]:
                continue
            score = overlap(c["text"], entry["text"])
            if score >= OVERLAP_MIN:
                row["flags"] = row["flags"] + [{"ts": c["ts"], "correction": c["text"][:160],
                                                "overlap": round(score, 2)}]
                if row["status"] == "active":
                    row["status"] = "flagged"
                if entry["id"] not in report["flagged"]:
                    report["flagged"].append(entry["id"])

        # unconfirmed: N sessions in its scope with nothing confirming it. Listed, never acted on:
        # only a guard block or the owner's hand can confirm most entries, so silence is not
        # evidence against them ("never read .env" is silent when it is working).
        scope = starts.get(entry["slug"], []) if entry["kind"] == "contract" else \
            [t for ts in starts.values() for t in ts]
        if row["status"] == "active" and sum(1 for t in scope if t > _reference(row)) >= sessions:
            report["unconfirmed"].append(entry["id"])

        if entry["id"] in report["flagged"] or entry["id"] in report["unconfirmed"]:
            report["texts"][entry["id"]] = entry["text"]
        if row != prev:
            row["updated_at"] = now
            changed.append(row)
    if apply:
        for row in changed:
            locked_jsonl_append(Path(root) / STORE, json.dumps(row, ensure_ascii=False))
    report["changed"] = len(changed)
    return report


def set_status(root: Path, entry_id: str, how: str) -> dict:
    """The owner's hand: `confirm` (verified_by owner, active, flags kept), `demote` (no longer
    loaded, kept in its file) or `restore` (active again after a demotion). Raises KeyError for an id the store has never seen."""
    row = load(root).get(entry_id)
    if row is None:
        raise KeyError(f"no verification row for {entry_id}; run the consolidation pass first")
    now = _now()
    row = {**row, "status": "active", "updated_at": now}
    if how == "confirm":
        row.update(verified_by="owner", last_confirmed=now)
    elif how == "restore":
        row["restored_at"] = now
    elif how == "demote":
        row["status"] = "demoted"
    else:
        raise ValueError(how)
    locked_jsonl_append(Path(root) / STORE, json.dumps(row, ensure_ascii=False))
    return row
