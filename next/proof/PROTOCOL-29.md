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

---

# Result: passed

30 December 2026. Drawn: 16 of 106 fixes. All three marks met.

| | twins | breaker |
|---|---|---|
| Claims, each with a test that failed twice | 22 | 12 |
| True, both sceptics | 22 | 11 |
| Worth fixing, both sceptics | 16 (73%) | 5 (42%) |
| Different faults worth fixing | 16 | 4 |
| Fixes that led to one | 10 of 16 | 4 of 16 |
| Tokens | 0.77 million | 0.65 million |

1. **Worth their time: yes.** 73%, 60% was needed.
2. **The fix is what helps: yes.** 16 against 4, five more were needed. No fault was found by both.
3. **Often enough: yes.** 10 fixes of 16, six were needed.

**What the team did.** Run on marimo's code of 29 December, 4 of the twins' 22 tests and 4 of the breaker's 12 pass. In all eight the test begins to pass at a commit titled "fix", for instance *generate valid Polars code for row sampling*, two months after our starting point. The other 13 twins worth fixing still fail today.

**What they look like.** The team repaired Polars code generation for "explode"; the twin is the Ibis code for the same step, which still drops rows. The team made one database engine read a whole column before settling its type; the twins are three other ways in with the same short look, one of which turns 0.5 into 0 without a word.

**What it doesn't show yet.** The twins hunter may search the whole code base, the breaker is bound to one change. So the gain may come from the freedom to roam and not from the fix. Test 30 separates the two, on another product. Two of the 16 are faults a breaker had found in marimo before (test 27); no hunter could know that. The sceptics are models, and agreed on 29 of 34.

**Departures.** The breaker's empty folder for one fix was missing; its own list says "12 tried, 0 kept", so an empty one was put back before scoring. One twins hunter filed two proofs under each other's fix; neither counted as worth fixing. Commands of all six hunters and both sceptics were searched for history, other versions and the web: none. Nothing was reported to marimo.
