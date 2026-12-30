# Test 29: does a fix show where its twins are?

Written before the fixes were drawn and before anybody ran.

**Why.** Reviewing each new change harder has failed four times (tests 25 to 28). A check that knows nothing of a team can only guess what matters to it. A fix is different: the team has said, with its own time, that this mistake hurts. Lessons from old bugs, written down and handed to a reader of new changes, did not help (test 24). Here the lesson is used at once and on the code that exists: where else is this mistake now?

**Fixes.** marimo, first-parent changes from 1 September to 31 October 2026 whose title begins with "fix", which change Python in the product and a Python test. The first 16 in hash order. Two months are left after them, so that we can see what the team later repaired itself.

**Two hunters, the same low-cost model**, the same 16 fixes, with the code as it stood right after each:

- *twins*: `twins.md`.
- *breaker*: `breaker.md`, which treats the fix as any other change and tries to break it.

At most five claims a fix. Only claims whose test `proof.py` itself sees fail twice count.

**Who decides.** As in test 28: one list, places and sentences only, no tests, no hint of two hunters; two sceptics apart, who run the code and say *fix*, *minor*, *meant* or *wrong*, and which claims are the same fault. **Worth fixing** means both say *fix*. The same fault counts once for each hunter.

**It passes only if all hold:**

1. **Worth their time.** At least 60% of the twins' claims are worth fixing.
2. **The fix is what helps.** *twins* finds at least 5 more faults worth fixing than *breaker*.
3. **Often enough.** At least 6 of the 16 fixes lead to a fault worth fixing.

**Reported without a mark:** how many of the claims the team has itself put right by today (the test passes on the newest code), tokens, and how many of them *breaker* found as well.

**Known weaknesses.** One product, and one we have used before, though not these fixes nor this question. The sceptics are models. If it passes it must be repeated on another product before we say it to anybody.
