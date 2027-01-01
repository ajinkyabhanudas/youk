# Test 24: can youk show a team what gets past its checks, and close the gap?

Written before any check was run on any case.

**The bugs.** Real ones that reached the main code of two products, found by `proof.py find`: Healthchecks (Oct 2025 to Dec 2026) and PostHog (1 Nov to 9 Dec 2026).
- Healthchecks: a bug counts when the test that came with its fix fails on the change that let it in and passes on the fix. No judge. 11 did.
- PostHog's tests can't run here, so an agent reads both changes and says whether the first let the bug in. The first 20 it accepts, in hash order, are used.
- Quiet changes, 10 and 12, that nobody repaired: what a check says there is counted as noise. Some may hold bugs nobody has found.

**The checks.**
1. *rules*: ruff with its bug-finding rules (B, S, F, PLE, PLW, RUF, ASYNC, DTZ, BLE). Python only. It stands in for rule-based tools; it is not Sonar.
2. *guards*: the 34 checks learned from PostHog's June to September fixes (test 21).
3. *reader-1* and *reader-2*: the same low-cost model, two separate readings, same words.
4. *reader-taught*: the same again, given one page on what got past this team before. The page is written by an agent from earlier escaped bugs only: PostHog's fixes from 1 July to 31 October. For Healthchecks there is too little earlier history, so its readers get the same page: that tests whether such a page travels.

All readers see the change, its title, and the code base as it stood then, never later. At most five remarks a change, only what should be fixed before merging. They are not told how many changes hold a bug.

**The match.** An agent that sees only the bug, the fix and one remark, not whose it is, says whether acting on the remark would have prevented the bug.

**What would make this a real part of youk, all of:**
- *There is something to show:* the best single check catches under 80%, and the best and worst are at least 20 points apart.
- *It can be trusted:* the two plain readings agree on at least 75% of the bugs.
- *It can be acted on:* reader-taught catches at least 4 more bugs than the average plain reading, with at most 0.5 more remarks per quiet change.

If only the third fails, youk can show the gap but this is not how to close it.

**What it can't show.** Two open source products. These bugs got past the checks those teams already had, so they are harder than average. The older Healthchecks bugs may be known to the model. The judge is a model.

**Changed before any check was run.** Tracing 800 of PostHog's fixes gave 57 candidates. The judges were strict: 11 of the first 40 were accepted (one judge 3 of 20, the other 8 of 20). So all 57 are judged and every accepted one is used, though they will be fewer than 20. The marks stay as they are.

## Result: it shows the gap; the taught page does not close it

**A correction made after the scores were seen.** Reading the misses showed that 4 of the 25 bugs were older: the blamed change had only moved the code. That was a fault in the tracing. The tool now turns such cases down, and a test covers it. Both counts are given; no pass mark changes either way.

| Check | As first run, 25 bugs | Corrected, 21 bugs | Where the share may truly lie | Remarks per quiet change |
|---|---|---|---|---|
| reader-taught | 9 | 9 (43%) | 24–63% | 0.2 |
| reader-1 | 8 | 8 (38%) | 21–59% | 0.2 |
| reader-2 | 6 | 6 (29%) | 14–50% | 0.2 |
| rules (ruff) | 1 | 0 | 0–15% | 0.4 |
| guards (test 21) | 0 | 0 | 0–15% | 0 |
| all together | 10 | 9 (43%) | | |

The 21 are 7 from Healthchecks, proven by running, and 14 from PostHog, judged; 43 more PostHog cases were turned down. 22 quiet changes. Two judges, apart, agreed on all 94 remarks.

- **Something to show: pass.** The best check catches 43%, and best and worst are 43 points apart.
- **Can be trusted: pass.** The two plain readings agree on 19 of 21 bugs (75% needed).
- **Can be acted on: fail.** The taught reader caught 9 against an average of 7. Four more were needed; two is within chance.

**What this corrects.** In tests 22 and 23 the same kind of cheap reviewer stopped 29 of 32 planted flaws. Of real bugs that had reached the main code it caught about a third. The two sets differ in more than that, but concluding from planted flaws that checking code was solved was wrong.

**A second reading by the same model added nothing.** reader-2 found no bug that reader-1 had missed.

**Limits.** Small numbers, two products. These bugs had already got past each team's own checks, so shares are lower than over all bugs. PostHog's cases had to be visible to "a careful reader", which leaves out harder ones. Readers and judges are the same model family. Some remarks counted as "other" may be real faults nobody has fixed.
