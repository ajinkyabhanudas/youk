---
name: both
description: "Use when building anything people will run part of a business or their week with (a tracker, dashboard, order book, rota, inbox, report, tool), and when changing one because the owner did not like it. Makes sure the result is both something they will really use and something that moves their number. Not for bug fixes, refactors or small edits."
---

# Both

A build earns nothing if nobody uses it, and nothing if it is loved but leaves people doing what they did before. First versions tend to miss the first; versions corrected to please the owner tend to lose the second, and nobody notices. Hold both.

## 1. What earns

Name the one number that is better if this works (money in, customers kept, hours, things not missed). Find the records of what people did and what came of it: exports, logs, sheets, tables, git history. Put them in the shape the top of `payoff.py` describes and run
`python3 payoff.py records.json --plan plan.json`. Write `EARNS.md` beside the build, three lines: which items to act on and how; where acting adds nothing; what the week is worth. Only what the script shows. If it says WEAK, say so there and to the owner, and offer the week only as something to try.
If there are no records, invent nothing. Either way make the build record what was done and what came of it, "left alone" included, so the next run can tell.

## 2. What they will use

From the request alone, for each person who touches it: where are they, what is in their hands, how long have they got; what do they use today (a notebook page, a sheet on the wall, a statement); what do they do with their hands right after looking. **Build that thing**, with its own name and its first screen ready for that moment.
Not a dashboard, a to-do list or a system.
The first screen fits one glance on a phone, about seven things at most, in the order this person would work; everything else is folded away under a plain name. Half the words you want to write. If the work is unpleasant (chasing, bad news), show one at a time and no total.
If they will show it to somebody, make the one page they would hand over, and put the working list behind it. Let them correct, reword or add a note to anything it says.

Put what earns **inside** it, where they already look: the few rows worth acting on this week carry the action, one line of why in their words, and one tap for "did it" and what came of it. They are marked and come first within the thing, never instead of it, and never as a separate list of advice. An action that takes minutes keeps its own name, so the person knows which one to do. Rows where acting adds nothing say so quietly. No percentages, scores or estimates on screen.

Then make sure of what costs trust, wherever it applies:
- Nothing already recorded changes or vanishes silently. A new price, rule or usual applies from a date. Corrections show.
- Unknown is shown as unknown, never as none or fine.
- What repeats is there next time without typing it again; a one-off change stays one-off.
- Each sheet or message holds only what its reader may see, and stands alone on paper if they would print it.
- Totals agree with what is under them when added by hand. Say what is waiting, how long, and as of when; say plainly when there is nothing.

## 3. Rehearse before they see it

Give the build, the request and `USE.md` to a fresh small agent that built none of it. It uses the build as those people in a real browser (`play.js`), writes notes, and writes the week it would do from the build as `week.json`. Run `python3 payoff.py records.json --check week.json`.
Fix every note about the wrong thing or trust, and anything under 80%. Repeat once if either failed.

## 4. When the owner reacts

List every single thing in their reply, asked or grumbled about, and do each one to the letter; add nothing they did not ask for. Where they say it is too much, take away. **EARNS.md stays**: move it to a better place, say it more simply, never drop it.
Then have a fresh small agent do only the last part of `USE.md`, the week, and run `--check` again. Under 80%, fix that and nothing else. If they want the earning part gone, tell them in one line what it is worth, and do as they say.

When you hand over, say in two lines what it is and what it should add to their number, and how they will see whether it did.
