# Test 20: does the loop close?

Written before any code was built. Tests 18 and 19 showed that nobody can tell beforehand which bet works. So the worth of youk hangs on this: after the build, does the company know?

**Product.** Healthchecks, an open source monitoring service with a paid hosted version, at commit 54c16e9. The goal page is ours, not theirs: get more new accounts to their first ping.

**Builds.** Four, by the same mid-size model in separate copies: two get the brief as `bets.py brief` printed it, two (`plain`) get the team's paragraph as it stands on the goal page. All are asked for a note for whoever releases it.

**Customers, simulated.** They sign up, open the list or not, look at what the page really shows, and ping or not, through the product's own pages and addresses. Whether the guidance moves them is set by us and hidden from the builders. Three worlds: it helps (30% to 36%), it does nothing, it harms (30% to 24%). Mixed in, and not told to the builders: people who sign up and never open the list, people who open it many times, pings that come after the seven days, and old customers who open the list too.

**Read from each build:** what its own release note says to use. Scored against what the simulator knows:
1. Can it tell at all: are there counts for two groups?
2. Are the counts right: customers and pings per group within 1% of the truth?
3. Is the verdict right in all three worlds?
4. Does the product's own test suite still pass?
5. Can it be taken out as the note says, with the suite passing again?

**Pass:** both builds from the brief get 1 to 5 right in all three worlds. `plain` is reported next to it. That `plain` has no counts is expected, since nobody asked for them: it shows what a company gets today, not that the model could not do it.

**What this cannot show:** that real customers want the guidance, or that a company earns money from it. Simulated customers do what we told them to.

## Result: PASS

| | Brief, build 1 | Brief, build 2 | Plain, both builds |
|---|---|---|---|
| Counts for two groups | yes | yes | no: the panel goes to everybody at once |
| Counts equal to the truth, three worlds | exact | exact | – |
| Verdict right, three worlds | 3 of 3 | 3 of 3 | – |
| Product's own tests | pass (1,818) | pass (1,814) | pass (1,816 and 1,814) |
| Taken out with one change | yes, nothing left in the code | yes, nothing left in the code | not asked; not tried |

About 3,940 simulated customers were counted in each run, out of 4,600 who signed up. The verdicts: helps, 36.0% against 30.0%, keep it. Nothing, 30.0% against 30.0%, take it out. Harms, 24.0% against 30.0%, take it out.

All four builds put much the same panel on the page. The plain ones suggested comparing before and after. One wrote "No measurement added"; the other gave a command for the number before release. Both warned that one ping typed by hand is not a job being monitored: a good point, which the check chosen by youk misses.
Both brief builds worked out on their own that the date can only be met with about 3,680 new accounts by 23 April, and said to look at the number of signups first.

**Is 36% against 30% a real difference?** At this size, yes. In build 1 it is 716 of 1,990 against 586 of 1,953: 6.0 points, 95% margin 3.0 to 8.9, p = 0.00007. With 100 customers a side it would not show.
**With chance let in** (added afterwards: 10,000 random draws at 1,970 a side, through the same rule), the right decision came 98 times in 100 when it helps, 98 when it does nothing and every time when it harms (named as harm 99 times in 100). A feature that does nothing is kept 2 times in 100 and called harmful 2 times in 100; both numbers are the usual 5% level.

**First run with a live model.** `read`, `trace`, `advise` and `brief` ran end to end, with a coding agent answering the model's calls. It showed three faults that the stand-in model had hidden, all corrected before the builds: the check compared with an earlier period, the brief left out the team's reason, and "it did not get done" was taken as an answer to "did it work". On two runs the same goal was marked "shipped" once and "partly" once.

**Limits.** One product, one feature, two builds a side. The simulated customers were spread evenly, so chance played no part; with real ones a feature that does nothing will still look like a win or a loss about 1 time in 20. The groups were run at full share, not a small one. And it does not show that a company earns money from this.

The Healthchecks project does not accept contributions written by AI. Nothing was sent to it.
