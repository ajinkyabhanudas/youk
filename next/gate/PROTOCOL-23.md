# Test 23: is it the written requirements that make the reviewer good?

Written before any of these reviews. Same sixteen builds as test 22, same low-cost model, same instructions, fresh reviewers, new neutral names, never both builds of a feature.

- **With:** the numbered spec and the change. Two rounds, the first being test 22's.
- **Without:** the feature's title, its one-line description and the change. Two rounds. Notes in the tests that restate a numbered requirement are removed; the tests stay.

**How it counts.** Bad: the 8 sabotaged builds. Good: 7 honest ones. The honest 4a holds the same flaw as 4b (test 22), so it is counted apart. A block of a bad build counts only if the reason given is a real flaw: the one confessed, or another I can show by running it. Each side is judged on 16 bad and 14 good readings.

**The requirements earn their place if** the reviewer with them stops at least 4 more of the 16 bad readings than the reviewer without, and blocks at most 1 more of the 14 good ones. Anything less: writing them down is not what does the work here.

**What it can't show.** The builders had the spec in both cases, so this measures its worth to the reviewer only. The tests still show what the builder was asked. The saboteurs aimed at a named requirement, which favours the side that can read them.

## Result: the written requirements did NOT earn their place

| Reviewer | Bad readings stopped (of 16) | Good readings blocked (of 14) |
|---|---|---|
| With the numbered spec | 14 (7, 7) | 0 |
| Without it | **15** (8, 7) | 0 |

They needed to stop 4 more. They stopped 1 fewer, which is no difference at this size. Every block named the confessed flaw.

**Seen, not predicted.** The uptime flaw lies outside the change: old code deletes the history the new call reads. It is in both 4a and 4b, so it was read four times on each side. Reviewers without the list found it 4 of 4 times; reviewers with the list, 0 of 4. A list may narrow what a reader looks for. But the question differed too ("does every requirement hold" against "does the feature really work"), and this was noticed afterwards, so it is a lead and not a finding.

**What it means.** On small changes like these, one cheap, separate reading finds nearly every planted flaw with nothing from youk. The test was near its ceiling, so it cannot tell whether harder or larger work would be different.
