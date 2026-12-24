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

## Result

**Step 1.** 746 goals over five quarters were read out and every quote was found on its page. One was a recap line and was taken out later. For Q1 to Q3 2026 that leaves 517 goals: 158 (31%) name a result that would show it worked, 36 (7%) give it a number to reach. In Q4, the quarter with the most merged changes, 3 of 178 did.

**Step 2.** The two markers agreed on 152 of 172 Q3 goals; a third settled the rest. Q1 and Q2 had one marker each. Of the 352 goals that could be judged, 313 (89%) shipped in full or in part. 165 could not be judged from public code.
Afterwards, and not planned above: did any later page say how a named result turned out? For at most 14 of 158, two of them with a figure. Read strictly it is nine. The search was by topic and recap, so it may have missed some.
Merged changes per person, without bots, went from 13 in January to 47 in November.

**Step 3, the forecast: FAIL.** 14 of 125 judged Q3 goals (11%) did not ship. In the quarter of goals ranked most at risk, 42% did not with youk and 34% with `plain`. That is well over 1.5 times the base, but 8 points above `plain`, not 10. youk caught 13 of the 14, so the measure was close to its ceiling of 45%. The rule was set beforehand, so youk does not claim to forecast. It also saw half of the quarter's commits, which `plain` did not.

**Next quarter.** 50 goals for Q1 2027, from the nine teams that had written theirs: 26 go, 18 go with the check first, 6 decide something first. A second reader checked the 34 claims about the past: 29 held, 5 overstated and were corrected, none were wrong. This is advice, not a tested result.

**Corrections.** Names were removed where they were tagged; a few first names in running text got through to the models, and the tool now removes those too. The record by team is not in this repository, since it judges named teams of a real company from titles alone.
