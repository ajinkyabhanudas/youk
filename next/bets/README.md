# Bets: did what we built matter?

Coding agents have made it cheap to ship. The record of whether it was worth shipping is usually missing. This tool rebuilds that record from what a software company already has in git, reads the next quarter against it, and keeps asking until each bet has an answer.

| Step | What it does | What code checks |
|---|---|---|
| `read` | lists the goals each team page set, as the page stood on a date | the quote is on that page |
| `trace` | says what became of each, from the merged changes and the team's next page | the commits exist; "shipped" with no commit becomes "cannot tell"; an answer is quoted from the page |
| `advise` | before the quarter starts: what your own past says about each new goal, the one result that would settle it, when it is due, what would mean stop | past goals exist; a second reader must agree with each claim; "do not start" needs a past goal |
| `due` | fails when a check is due and nobody has answered it, so it can sit in CI | |
| `answer` | records how a bet went | |
| `page` | one page for the head of product | |

Run `python3 next/bets/bets.py --help`. Python standard library only. It works with any model: set `YOUK_URL`, `YOUK_MODEL`, `YOUK_KEY`, and `YOUK_API=anthropic` for that format. The pages, goals and change titles go to the model you set. Names tagged on the pages are taken out first; other names are not.

**Tried on one real company,** PostHog, which keeps its goals and code public. [The rules, results and limits.](PROTOCOL.md) That run used the same prompts through coding agents; the steps as wired in `bets.py` have so far run only with a stand-in model.

**What is not shown.** That following the advice pays. That takes one company, one quarter, and somebody who answers the checks.
