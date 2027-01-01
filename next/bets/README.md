# Bets: who answers for what the agents build?

Coding agents have made it cheap to ship. Who answers for each bet, how sure they were, and what came of it is usually not written down. This tool rebuilds that record from what a software company already has in git, reads the next quarter against it, and keeps asking until each bet has an answer.

| Step | What it does | What code checks |
|---|---|---|
| `read` | lists the goals each team page set, as the page stood on a date | the quote is on that page |
| `trace` | says what became of each, from the merged changes and the team's next page | the commits exist; "shipped" with no commit becomes "cannot tell"; an answer is quoted from the page |
| `advise` | before the quarter starts: what your own past says about each new goal, the one result that would settle it, when it is due, what would mean stop. It does not say whether the bet will work, because [that cannot be told beforehand](PROTOCOL-19.md) | past goals exist; a second reader must agree with each claim |
| `own` | puts on record who answers for a bet and how sure they are that it will work, before the build. It is never sent to a model | refused once the answer is in |
| `brief` | what to hand to any coding agent: the smallest version that answers the question, behind a switch, with both groups recorded, and how many customers the check needs | refuses a bet without a check, or one that nobody answers for |
| `measure` | reads the counts and says keep it, take it out, or keep running | the arithmetic is code, no model; an early lead does not count; a broken split is refused |
| `due` | fails when a check is due and nobody has answered it, so it can sit in CI | |
| `answer` | records how a bet went, for checks that are not a split of customers | |
| `account` | how much is on record, and whether bets people were 70% sure of work about 70% of the time. By how sure, never by person | says when there are too few to compare |
| `page` | one page for the head of product | |

Run `python3 next/bets/bets.py --help`. Python standard library only. It works with any model: set `YOUK_URL`, `YOUK_MODEL`, `YOUK_KEY`, and `YOUK_API=anthropic` for that format. The pages, goals and change titles go to the model you set. Names tagged on the pages are taken out first; other names are not.

**The whole loop, on a real product with simulated customers:** [it closes.](PROTOCOL-20.md)

**Tried on one real company,** PostHog, which keeps its goals and code public. [The rules, results and limits.](PROTOCOL.md) That run used nearly the same prompts through coding agents. `bets.py` itself has since run end to end with a live model, on two goals.

**How much a well-run company has on record.** At PostHog, over 517 goals, Q1 to Q3 2026: at most 226 name a person next to the goal, 158 name a result, 9 speak of doubt about the idea and none gives a chance. 5 have a person, a result and a later answer. Counted by a word search of the public pages, so a team may answer for a goal without saying so there. The nine were picked by one reader.

**What is not shown.** That people give honest chances, or that writing them down changes what gets built. That following the advice pays. That takes one company, one quarter, and somebody who answers the checks.
