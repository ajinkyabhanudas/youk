# S21 Verified memory

Size M. Depends: S02. Metric: V1 (repeat corrections). Precedes E2.

**Goal.** Contracts and learned patterns are checked against what happened later, and stale or wrong ones are retired.

**Why.** Anthropic's agent-memory post (2026-11-06): "a note that's wrong from the start or that drifts ... can be read,
and trusted, by Claude in a later session"; fixed write rules ("record only failures") cut the memory gain; letting the
model judge salience did better; the best runs stored rules with how they were verified; longer instruction files reduce
adherence. youk holds 208 contracts and its extracted patterns, and none is ever re-checked. Since 2.1.348 Claude Code no
longer presents MEMORY.md as strict instructions, so a rule that must hold belongs in code (S12a) or a short CLAUDE.md.

**Load.** `servers/shared/contracts.py`, `servers/shared/pattern_entry.py`, `servers/shared/events.py`, the `/learn` and
`/done` skills, `knowledge/contracts-classified.json`.

**Verify first.** What evidence a contract or pattern carries today (source session, date, support count), and whether the
ledger can tie a later correction to the contract it should have prevented.

**Build.**
- Each entry carries `verified_by` (test, gate block, owner confirmation, or none) and `last_confirmed`.
- A consolidation pass (offline, explicit command, not session start): an entry contradicted by a later correction is
  flagged; one unconfirmed for N sessions drops out of the always-on set (kept, restorable).
- Drop fixed rules about what `/learn` writes; state the purpose of memory instead.

**Tests.** Consolidation on a synthetic ledger: a contradicted entry is flagged, an unused one demoted, a confirmed one kept.

**Out of scope.** Model-run "dreaming" over transcripts (privacy, ADR-011); this pass uses the ledger only.

**DoD.** Standard DoD.

**Kill criterion.** If E2 shows no forward transfer with verified memory against memory off, memory leaves the always-on set.

**Handoff.** Count of entries flagged and demoted on the owner's data.

**Status 2026-12-22: built and tested; the handoff counts wait on the owner's data.**
- Verify first, found: a contract line in `contracts.md` carries no date, source or support count
  (`compaction.write_contracts` appends bare lines). A global pattern has `created_at`, `confirmed_count`,
  `evidence_level` and provenance. The ledger stores no text: gate blocks name the guard rule
  (`gate/contract.<rule>`), and corrections come from `knowledge/corrections.jsonl`, tied to a project through
  the hashed session id of a session start. So a correction can be tied to a contract only by wording overlap,
  and only to one that was already known when the correction came.
- Built: `servers/shared/memory_verification.py` and `scripts/consolidate_memory.py`. Confirmed = a guard block
  whose rule text overlaps the entry (verified_by gate) or a pattern confirmed or tested since. Flagged = a later
  same-project correction that overlaps it; it keeps loading and is never demoted, because restating a rule shows
  it matters. Demoted = active and unconfirmed for N sessions in its scope; `project_contracts` and
  `ranked_global_lessons` skip it, `--restore` brings it back. Shipped default contracts are never tracked.
- `/learn` Phase 5: the fixed "only write what is worth accumulating" rule is now the purpose of memory, plus a
  "Verified by" line.
- Limits: overlap is word-based (two or more shared content words, half of the shorter entry), so a correction
  in other words is missed and a long generic one can match. Contracts are first seen by the first pass, so the
  first `--apply` flags no contract; flags start from the corrections after it. Demotion of a contract no guard
  covers depends on the owner confirming it (`--confirm`), which nothing prompts yet.
- Handoff: run `python3 scripts/consolidate_memory.py` (report only) on `~/.claude/youk`, then `--apply`.
  Not run here: this container has no owner data.
- 2026-12-22, after the first real run: automatic demotion removed. Silence is not evidence against an entry; unconfirmed ones are listed and only `--demote ID` stops one loading.
