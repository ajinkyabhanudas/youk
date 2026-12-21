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
