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

## Result: fails. Being told to check harder does not close the gap

36 real bugs (128 traced, 92 turned down by the judges) and 24 quiet changes.

| | reader | checker |
|---|---|---|
| Bugs caught | 7 of 36 (19%; may be 10–35%) | 10 of 36 (28%; may be 16–44%) |
| Remarks per quiet change | 0.29 | 0.33 |
| Remarks on buggy changes that did not name the bug | 14 | 12 |
| Tokens written | 226,000 | 295,000 (1.3 times) |

- **Catches more: fail.** Three more; four were needed. All three bugs that only one of them caught went to the checker, which happens by luck one time in eight.
- **No crying wolf: pass.** **Worth its price: pass.**

As agreed beforehand, `checker.md` is removed. Its text is in the history of this file's folder. It leans the right way and is cheap, so a larger trial could still show a small gain. It is not what closes a gap of 26 in 36.

**What the last two tests say together.** Telling the same model more, first a page of lessons (9 against 7 of 21), now a way of working (10 against 7 of 36), gave a little each time and never enough to rule out luck. In test 25 the checker caught everything the reader did, and both missed the same 26.

**What the 26 have in common** (sorted by us afterwards, so a lead and not a finding): about nine show only when the change meets an outside service or a real load. A plan that keeps logs for less than 30 days, a provider that turns down one page, a query that is slow for teams with much data.

**Limits.** One product, one low-cost model. The judges who chose the bugs are the same model. A usage limit stopped all ten reviewers half-way; they went on from where they were. Two of 43 remarks split the matching judges and count as no. Reviewers installed public packages; none of the three extra catches rests on one. One reviewer went past its instructions and started a database to try a query; that catch would count either way.
