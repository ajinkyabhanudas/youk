# E2 Compounding test

Size L. Depends: E1, S11, S21. Metric: V1, compounding.

**Goal.** Measure whether youk's memory and contracts make later tasks in a project easier, which no one-shot battery can.

**Why.** SWE-Bench-CL and SWE Context Bench score chronological task sequences (forward transfer, forgetting). VibeMemBench found most memory systems fail to beat memory-off, mainly from volume and form. youk's brief is a memory system and has the same risk.

**Build.**
- Sequences of 4 to 6 related tasks per repo in commit order, mined with the same verification.
- Arms per sequence: memory off (bare), youk memory on (brief and contracts accumulating across the sequence), irrelevant-text control (same brief length, unrelated content).
- Metrics: pass rate, tokens and steps per task, repeated corrections on the same topic, forward transfer (later-task gain over memory off).
- Memory injected compressed and gated by task size, per the lean design.

**Verify first.** youk can carry state between runs inside the harness (its project slug and task graph persist across the sequence within one battery root).

**Kill criterion.** If memory on does not beat the irrelevant-text control, the brief's content is not the cause of any effect; cut it back.

**Handoff.** Per-sequence table and the forward-transfer estimate with interval.

**Status 2026-12-22: tooling built and tested; waits on more tasks and the owner's paid run.**
- Verify first, found: a headless run writes nothing a later session reads. Every hook ran for a simulated session
  in a scratch root; session start for the next one was byte-identical to a fresh install. Contracts come only
  from a person's corrections and the servers' session_end, and neither happens under `claude -p`. So "memory on"
  as carded would equal memory off by construction. The only thing that carried was the last session's
  `Active: editing <file>` line, from whichever project wrote last; fixed separately (brief scoped to the project,
  cleared on a fresh session).
- Owner's decision (2026-12-22): add a learn step. After each task in the `on` arm, a headless turn with no tools
  (`--tools ""`) reads the task, the hidden-test verdict and output, and the diff, under `/learn`'s own "What memory
  is for" text, and its lines (at most 5, each with "Verified by") are appended to the project's `contracts.md`.
  youk's normal per-prompt brief loads them for the next task. This tests youk's write-then-read loop, with the
  hidden-test result standing in for the owner's pushback.
- Control: the brief shows only contract lines that share a word with the prompt, so unrelated lines in
  `contracts.md` would never be shown. The control instead gets unrelated text in the arm's `CLAUDE.md`, as long as
  what the on arm's brief injected at the same position (measured by running the real prompt hook).
- Runner: `scripts/sim/run_sequence.py` (plan, run, report). Every task starts at its own parent commit; only memory
  crosses tasks. A real run needs `--cap-usd` and a `--pilot` whose design check can see the target on positions
  2 and later. Tests drive it on a real fixture repository with a fake agent and learner.
- Not enough tasks yet: the 25 usable battery tasks make at most 4 sequences of 5 (canopy 2, youk 2, stencil
  none). E1 needed about 14 informative tasks for a 30 point effect, so expect the design check to refuse until
  `scripts/sim/mine_tasks.py` adds tasks.
- Open, before the first real run: confirm the control's config-dir `CLAUDE.md` is loaded under
  `--setting-sources project,local` (the E1 full arm relies on the same thing, unconfirmed). A few cents:
  `CLAUDE_CONFIG_DIR=~/.cache/youk-e2/config/control claude -p "Quote your user memory verbatim" --setting-sources project,local`
  after one control run has written it.

Owner's run:
```
python3 scripts/sim/run_sequence.py plan
python3 scripts/sim/run_sequence.py run --dry-run
python3 scripts/sim/run_sequence.py run --pilot bench/results/pilot.jsonl --cap-usd <cap> --k 1
python3 scripts/sim/run_sequence.py report --results bench/results/e2-<date>.jsonl
```
