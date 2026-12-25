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
