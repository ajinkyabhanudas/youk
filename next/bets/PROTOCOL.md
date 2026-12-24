# Test 18: a year of one real software company's bets (written before any goal was read out or judged)

**Company.** PostHog. It keeps each team's quarterly goals and its product code in public git repositories, so every past version can be read as it stood on a date.
**Goals.** Product and engineering teams only, as their pages stood on 15 Feb, 15 May, 15 Aug and 15 Nov 2026, and today for Q1 2027. Names of people are removed before anybody reads them.

**Step 1, the record.** For each goal: what is promised, and whether the page says which result would show that it worked, with a number. Every entry carries a quote, and code checks that the quote is on the page.

**Step 2, what became of it.** Every Q3 2026 goal is marked shipped, partly, or not shipped by the end of the quarter, or cannot tell, from the commit log up to 15 October and later pages. Two markers, apart, who see no forecast. Every shipped or partly needs a commit or a quote that code can find. Where they differ, a third decides.

**Step 3, the forecast.** On 15 August, which Q3 goals will not ship? Two arms, the same mid-size model:
- `youk`: this quarter's goals, the record of the two quarters before with what became of them, and the commit log up to 15 August.
- `plain`: this quarter's goals only, which is what a planning meeting has on the table.
Each gives every goal a chance of not shipping, from 0 to 100. Goals marked "cannot tell" are left out, and partly counts as shipped.

**Pass mark.** Of the quarter of goals youk ranks most at risk, the share that did not ship is at least 1.5 times the share among all goals, and at least 10 points above the same figure for `plain`.
**If it fails,** youk does not forecast. The record can still stand by itself, as a record.

**What this cannot show.** Whether a goal that shipped was worth it: PostHog's own numbers are mostly not public. A page without a number may have one inside the company. Models may have read some of this in training; 2026 is recent, and `plain` has the same advantage.
