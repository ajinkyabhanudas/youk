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

## Result

**Step 1.** 87 experiments were found: 70 from merged changes and 17 more, added before any forecast, that only carried a result label on their tracking issue. The two readers agreed on 83. 72 have a clear outcome: 53 won, 19 lost. Of those 72, three have a measured figure in the public issues and changes. Comments and dashboards could not be read, so the figures may be there.
Those that ended up to 2024: 50 won, 12 lost. In 2025 and 2026: 3 won, 7 lost. Why is not known. Few cases, and what gets a clean-up change may have changed.

**Step 2: FAIL.** 40 experiments, 27 won and 13 lost. AUC 0.56 for `youk`, 0.55 for `plain`; 0.5 is a coin toss, and 0.65 was needed. In the ten ranked worst by either, three lost, about what chance gives. Knowing the company's past did not help to tell which idea wins.

**Step 3.** No saving is claimed. GitLab's own figures for one quarter, August to October 2020: $1.06 million in yearly contract value against a target of $850,000, of which $698,000 came from automating renewals. One checkout experiment gave 2 points more completed purchases, which GitLab put at $27,271 a quarter.
The sales figures in GitLab's issue template are made-up examples and were not used.

**What changed because of this.** youk no longer gives a go or a no before the work starts. It says whether there is a way to tell, writes the brief for the coding agent so that the answer gets recorded, and judges the numbers when they are in. `measure` was run on a public retail test with 42,600 customers (Hillstrom): of those who got the men's email 1.25% bought, of those who got none 0.57%. Verdict: keep it. That shows the sum is right on real data, not that youk earned the money.
