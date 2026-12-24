# Test 19: would the calls have paid?

Written before any outcome was read out. Test 18 could not say whether following youk pays, because PostHog's results are not public. GitLab runs its growth experiments in public: the hypothesis, the code, and which version was kept. That is a real company, real customers and a real outcome for each bet.

**Data.** Issues and merged changes in GitLab's public projects, 2019 to 2026, read without an account. Comments need a login, so they were not read.

**Step 1, outcomes.** For each experiment that ended: what it tried and expected, when it started and ended, and whether the new version was kept ("won") or taken out ("lost"). Each outcome needs a quote from a merged change or issue, checked by code. Ended because it was abandoned, or with no clear side, is "unclear" and left out. Two readers; where they disagree it is left out.

**Step 2, the calls.** Sorted by start date. The first 40% are only history. For each later one, two readers on the same model give the chance that it won:
- `plain` sees what it tried and expected.
- `youk` sees the same, and the outcomes of experiments that had **ended before this one started**.
Neither sees the outcome, the end date, or that others exist. The model may know GitLab's product today; this helps both.

**Pass:** AUC for `youk` at least 0.65 and at least 0.05 above `plain`. With some 30 to 60 cases chance alone moves AUC by about 0.08, so a pass is a sign, not a proof, and a fail is a fail.

**Step 3, money.** Only if step 2 passes may youk claim a saving. Either way: the days and merged changes spent on experiments that lost are counted, and any money or lift GitLab itself published is quoted. Anything worked out from an assumption, such as what an engineer costs, is called an estimate and shows the assumption.
