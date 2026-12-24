# Test 25: does checking what a change rests on catch more than reading it?

Written before any reviewer ran. The cases were still being traced.

**Why.** In test 24, 12 of 21 real bugs got past every check. Several rested on a fact outside the change: a service's page limit, half-hour time zones, a record already waiting. `checker.md` tells a reviewer to list what the change rests on and check each item.

**Fresh bugs.** The idea came from the misses in test 24, so none of those cases is used. New ones: PostHog, changes and fixes from 1 September to 31 October 2026, 1,700 fixes picked by hash, traced by `proof.py find`. Accepted or refused by low-cost judges who see the change and the fix. Every accepted case is used. 24 quiet changes.

**Two reviewers, one low-cost model.** Same changes, same tool to look at the code as it stood that day, lists of equal length, shuffled apart.

- *reader*: the words of test 24.
- *checker*: the same task with `checker.md` in place of "two to five looks", and leave to run small scripts and read public packages.

Neither may search the web, where the later fix could be found. Two judges, apart, say blind whether a remark names the bug. Where they differ it counts as no.

**It passes only if all hold:**

1. **Catches more.** The checker catches at least 4 more bugs than the reader, and the bugs only one of them caught lean its way by more than chance (one-sided sign test under 5%).
2. **No crying wolf.** At most 0.3 more remarks per quiet change.
3. **Worth its price.** At most 3 times the reader's tokens.

Reported as well: what both catch together, what neither does, and the share of remarks on buggy changes that name the bug.

If the first fails, more checking by the same model does not close the gap, and `checker.md` is removed.
