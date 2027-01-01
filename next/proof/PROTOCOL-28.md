# Test 28: when it speaks, is it right?

Written before the changes were drawn and before any reviewer ran.

**Why.** Four tests asked whether a reviewer names one known bug. Test 27 ended with a lead: most of the breaker's other claims were real faults too, each with a test to show it. A team that gets remarks on every change asks something else: is this worth my time? A reader's remarks have never been checked that way here.

**Changes.** pydantic-ai: a public Python product from a funded company, carefully reviewed before merging, not used before in these tests. Ordinary changes, nobody picks them for having a bug: merged between 1 and 20 December 2026, adding 20 to 400 lines of Python to the product (tests don't count), the first 24 in hash order.

**Two reviewers, the same low-cost model**, the same 24 changes: *reader* and *breaker*, both in the words of test 27. Of the breaker's claims only those whose test `proof.py` itself sees fail twice count.

**Who decides.** All claims of both are put in one list per change, in hash order, as place and sentence only: no tests, no hint that there are two reviewers. Two sceptics, apart, act as the maintainer. They have the code as it stood and can run it. For each claim: *fix* (true, somebody would really meet it, a repair would be merged), *minor* (true but too small or rare to bother), *meant* (deliberate or reasonable) or *wrong*. A claim is **worth fixing** only if both say *fix*, and **true** only if both say *fix* or *minor*.

**It passes only if all hold:**

1. **Right when it speaks.** At least 60% of the breaker's claims are worth fixing.
2. **Better than reading.** That share is at least 20 points above the reader's, by more than chance (one-sided Fisher test under 5%).
3. **Not by keeping quiet.** The breaker has at least as many claims worth fixing as the reader.
4. **Worth running.** It finds something worth fixing in at least 6 of the 24 changes.

**Reported without a mark:** the share that is true, tokens, and which claims pydantic-ai has since put right by 25 December 2026 (the breaker's tests run on that code).

**Known weaknesses.** One product, again Python, easy to run. The sceptics are models too, one of them stronger than the reviewers; they judge, no maintainer did. The breaker's sentences may sound surer than the reader's, though the sceptics are told to run and not to trust. Claims in one change can hang together, which makes the chance figure a little too kind.

---

# Result: failed

30 December 2026. Drawn: 24 of 439 changes. Marks 1, 2 and 4 missed, mark 3 met.

| | reader | breaker |
|---|---|---|
| Claims on 24 changes | 3 | 6 |
| True, both sceptics | 3 | 6 |
| Worth fixing, both sceptics | 2 | 2 |
| Changes with something worth fixing | 1 | 2 |
| Tokens | 0.46 million | 1.28 million |

1. **Right when it speaks: no.** 2 of 6 worth fixing, 60% was needed.
2. **Better than reading: no.** The reader had 2 of 3.
3. **Not by keeping quiet: yes,** just: two each. One fault was found by both.
4. **Worth running: no.** 2 changes of 24, six were needed.

The two sceptics gave the same verdict on all nine claims. **Nothing said was false.** It was mostly small: a renaming wrapper nobody ships, a timeout of minus one. The breaker threw out some 280 suspicions to get there, so a proof does keep false alarms away. But on carefully reviewed code, looking harder at each new change finds little a team would act on, at almost three times the cost.

All six of the breaker's tests still fail on the code of 30 December.

**What we do with it.** Four tries at a better reviewer have failed (25 to 28). We stop trying. `breaker.md` stays as the yardstick for test 29 and is not offered as a feature. The way of proving a claim, `--proofs`, does what it should and stays.

**Departures.** One sub-package was missing from the path while the breakers worked, which touched two changes; one of them noticed and worked around it. It was put right before `proof.py` ran the tests. Tests that need a Temporal server could not run, which touched one change. Nothing was reported to pydantic-ai.
