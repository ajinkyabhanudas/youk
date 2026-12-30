# Test 31: does `hunt` find what matters, on a third product and in another language?

Written before the code base was cloned and before anybody ran.

**Why.** In [test 30](../proof/PROTOCOL-30.md) hunting was the yardstick and beat what was on trial. A number that nobody bet on beforehand is a lead. This is its own test, with the tool as a team would use it.

**Product.** Hono, a web framework in TypeScript that many companies build on. Not used before here.

**How.** `hunt.py start --starts 8` on the code as it stood on 30 September 2026: the files of the eight latest fixes at that time. The same low-cost model as before, `hunter.md` as it is. `hunt.py take` decides which claims stand. Then `hunt.py again` on the newest code: what has the team put right in the three months since, without having seen ours?

**Who decides what is worth fixing.** Two sceptics apart, in the words of test 28, with one line more, because in test 30 they waved nearly everything through: *You have a backlog of a hundred items. Say "fix" only if you would do this one this month.*

**It passes only if all hold:**

1. **Worth their time.** At least 60% of the claims kept are worth fixing by both sceptics.
2. **Enough of it.** At least 8 different faults worth fixing: one for each starting point on average.
3. **The team agrees.** At least 15% of the claims kept have been put right by the team since, by the test and by a commit whose change is plainly about that fault. Claims that stop failing for another reason don't count.

**Reported without a mark:** claims dropped, tokens, days until the team's own repair.

**Known weaknesses.** The sceptics are models. A web framework is easier to test than a product with a database and screens. The model may have met this code base, though not what happened after its training ended.
