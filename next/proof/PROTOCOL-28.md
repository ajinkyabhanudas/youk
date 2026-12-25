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
