# Test 27: does trying to break a change catch more than reading it?

Written before either reviewer ran.

**Why.** Tests 24, 25 and 26 tried lessons, a way of working and a stronger model. All read, and all caught nearly the same bugs. A reader must also choose between silence and noise. This reviewer runs the code, may suspect as freely as it likes, and may only speak with a test that fails (`breaker.md`). `proof.py check --proofs` runs each test itself and drops what does not fail twice.

**Bugs.** marimo, a public Python product from a funded company; changes and fixes from August 2025 to December 2026. Every bug is proven by running: the fix's own test fails on the change that let it in and passes on the fix. No judge chose them. The first 30 in hash order whose fault lies in Python, and 12 quiet changes that touch Python.

**Two reviewers, the same low-cost model**, the same 42 changes, shuffled apart.

- *reader*: the words of test 24, with the tool to look at the code.
- *breaker*: `breaker.md`, with the code base as plain files and a command that runs tests in it. No history, no web.

**Who decides.** Two judges, apart and blind, say for every remark of both whether it names the bug; where they differ it counts as no. For the breaker code decides as well: its test must fail on the change, still fail just before the fix, and pass with it.

**It passes only if all hold:**

1. **Catches more.** At least 5 more bugs than the reader by the judges, and the bugs only one of them caught lean its way by more than chance (one-sided sign test under 5%).
2. **Holds up without a judge.** By code alone it still catches more than the reader does by the judges.
3. **No crying wolf.** At most 0.3 more remarks per quiet change than the reader.

**Reported without a mark:** tokens for each, and what the breaker's tests on quiet changes say: each is run on the newest code too, since one that still fails there may be a live bug.

**Known weaknesses.** One product, easy to run. The bugs are of the kind a unit test can show, which suits the breaker; the claim is only about such bugs. The model may have met some of the older fixes; catches are given apart for bugs fixed before and after June 2026.

---

# Result: failed

25 December 2026. Marks 1 and 2 missed, mark 3 met.

| | reader | breaker |
|---|---|---|
| Known bugs caught, of 30 (judges) | 9 (17% to 48%) | 11 (22% to 54%) |
| Known bugs caught, by code alone | cannot be told | 9 |
| Remarks per quiet change | 0.6 | 0.5 |
| Tokens, 42 changes | 1.06 million | 1.38 million |
| Bugs fixed before June 2026, of 14 / after, of 16 | 5 / 4 | 7 / 4 |

1. **Catches more: no.** Five more were needed, it was two (one-sided p = 0.25). The breaker caught all nine of the reader's.
2. **Without a judge: no.** Nine against nine. The judges and the code never disagreed the other way: every bug the code confirmed, the judges confirmed too.
3. **No crying wolf: yes.**

So running does not lift the ceiling much either. Nineteen of the 30 got past both.

**What we noticed afterwards. No mark was set for this, so it is a lead and not a result.** A known bug is one bug. The breaker made 52 claims, each with a test that `proof.py` saw fail twice. We followed the other claims forward to marimo's code of 24 December 2026:

| The 52 claims | |
|---|---|
| Tests for the known bug, repaired by its fix | 11 |
| Tests that failed then and pass today: later work put it right | 12 |
| Still fail today, and two sceptics apart both say: real, worth fixing | 9 |
| Still fail today, sceptics say rare or small, disagree, or call it meant | 7 |
| Still fail today, but the test itself no longer fits today's code | 10 |
| Fail today for want of an import or fixture that is gone | 3 |

At least 32 of 52 were real faults worth somebody's time, and nobody had to take the reviewer's word. We can't say the same of the reader's 57 remarks: they come without proof, and nobody has checked them. That comparison is test 28.

**Departures.** One reader installed four public libraries to check a point, against "no web". One reader looked at this repo's own list of commits. Both could only help the reader. The breakers' commands were searched for history, other versions and downloads: none. "Later work put it right" means the test passes from a given commit on; most of those commits are fixes for that very thing, one is a speed-up and one a new feature. The sceptics saw that the claims came with tests. Nothing was reported to marimo.
