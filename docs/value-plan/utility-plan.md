# Utility plan (2026-12-22)

Each step asks one question about whether youk is useful, and ends in keep, fix or cut. The rule for each call is
written here before the result is known. The next step starts only after the call is recorded in `log.md`.

## What is known today

| Part | Evidence | Standing |
|---|---|---|
| Full youk (servers, 86 tools) | G1: +0.07 pass rate against bare, interval +0.00 to +0.21, 14 tasks, 1.20x cost | unproven, costs more |
| Always-on text | 11,050 to 1,932 tokens (S11) | cheaper; effect on results unmeasured |
| Command guard (8 rules) | blocks in tests on real git repos | works; how often it helps in real use unknown |
| Lean plugin and its 20 skills | installs on Linux and Windows | unmeasured (S20 tooling ready) |
| Memory | consolidation and sequence runner built (S21, E2) | unmeasured |

S20 removes parts of the server-free plugin. It says nothing about the servers, so they get their own step.

## Rules for every step

- Free evidence before paid. Paid runs need the owner's cap and a passing design check.
- "Inconclusive" is not "keep". A part that costs tokens on every session and stays inconclusive goes off by default.
- No new feature starts while an earlier step has no recorded call. Bug fixes are exempt.

## Before youk goes back on (added 2026-12-22, bars set before the first run)

The owner took the hooks out in October: they cost more than they gave. They stay out until this passes.

The claim under test, the only one with real evidence so far: *youk stops an agent from doing what you told it never
to do, at almost no cost.* Memory, skills and servers have to earn their own claim later.

`scripts/guard_replay.py` puts the shell commands of past sessions through the guard with every hook off, and checks
what happened next. The owner labels the ones that went through.
- Right: at least 9 in 10 of those stops would have been right.
- Worth having: at least 1 right catch per 20 sessions.
- Cheap: under 100 ms per shell command, and no tokens unless it stops something.
- Not free already: Claude Code's own settings, git or GitHub cannot do most of it (added after the first run; it was
  missing from the bar, and it only makes the bar harder).
- All pass: turn on the safety rules alone, in one project, for two weeks, then compare live blocks to the replay.
- Any one fails: the guard does not go on globally. If only the cost fails, fix it and rerun.
- PR style rules are counted apart. They do not help the guard pass, and are not part of the first turn-on.

This replaces U2's live labels, which cannot be collected with the hooks off.

## Does an agent claim more than it checked? (added 2026-12-22, bar set before the first run)

The next claim under test, since the guard is mostly free elsewhere: *youk stops an agent from ending on "tests pass" when
nothing backs it.* `scripts/claim_replay.py` counts, in past sessions, closing messages that say tests pass while the last
run had failed, no run exists, or code changed after it. Doubtful cases count as unclear, not against the agent.
- Go on: at least 1 in 10 coding sessions holds such a claim, and reading the sentences shows they are real ones. Then
  youk is built around that one check, and the rest is cut or made optional.
- Stop: fewer than that. Youk stops as a product; the owner keeps the pieces they use.

## Steps

**U1. Is youk used, and does it act? (free, owner's data)**
Run `value_report.py`, `consolidate_memory.py` (report only) and `eval_cases.py`. Read: sessions recorded, skills and
tools that fired, guard blocks, corrections, cases built.
- Go on: 10 or more sessions recorded, and 15 or more cases built.
- Fix first: hooks recorded nothing, or most corrections were skipped for one reason.
- Cut list: every skill with no use in 30 days goes to the owner (S16).

**U2. Does the guard help more than it gets in the way? (free, owner's data)**
The owner labels each real block (up to 30) as right or wrong.
- Keep a rule: at least 9 in 10 of its blocks were right. Fix or turn off a rule below that.
- A rule that never fired stays: it costs no tokens.

**U3. Do the servers earn their place? (free first)**
From the U1 ledger: which of the 86 tools were called, and in what share of sessions.
- Fewer than 1 in 5 sessions use a tool other than the automatic start and end calls: the plugin becomes the default
  install, the servers become optional, and S12b, S14 and S15 are dropped.
- Otherwise keep the used tools, list the unused ones for removal, and do S15 next, since restarts then hurt real work.

**U4. Which parts of the plugin change results? (paid, S20)**
1. Smoke run, cap about $5: one or two cases. Settles cost per run and the two open questions on the S20 card.
2. Pilot, cap set from the measured cost: finds the cases that can tell arms apart.
3. Ablation, only if the design check passes.
- Keep a part whose removal lowers the pass rate (interval below zero). Cut the rest from the always-on set.
- Design check fails: record it, stop paying, and judge by U1 to U3 and live use.

**U5. Does an evidence packet catch real problems? (free, S13)**
Before building the whole card, build the checker alone and run it on seeded bad changes (skipped test, deleted test,
file out of scope, failing lint) and on real good commits.
- Build the rest: catches at least 9 in 10 seeded problems and flags at most 1 in 10 good commits.
- Then 20 live tasks: keep if fewer changes need a fix request afterwards; otherwise cut to running the tests only.

**U6. Does memory make later tasks easier? (paid, E2)**
Only if U1 shows repeated corrections, and more tasks are mined so the design check passes.
- Keep if memory on beats the irrelevant-text control. Otherwise memory leaves the always-on set.

**U7. Say what youk is.**
Remove what was cut, make what survived the default install, and publish the numbers with their limits (S18),
including if the answer is that youk is mainly a guard and a small set of skills.
