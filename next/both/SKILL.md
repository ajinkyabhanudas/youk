---
name: both
description: "Use when building anything people will run part of a business or their week with (a tracker, dashboard, order book, rota, inbox, report, tool), and when changing one because the owner did not like it. Makes sure the result is both something they will really use and something that moves their number. Not for bug fixes, refactors or small edits."
---

# Both

A build earns nothing if nobody uses it, and nothing if it is loved but leaves people doing what they did before. So: first the thing they would recognise, then a small part inside it that learns from their own results which few things are worth doing.

## 1. The thing

From the request alone, for the person who will touch it most: where are they, what is in their hands, how long have they got; what do they use today (a notebook page, a sheet on the wall, a message); what do they do with their hands right after looking. **Build that thing**, with its own name, its first screen ready for that moment. Not a dashboard, a to-do list or a system.
- The first screen fits one glance, about seven things at most, in the order this person works; the rest is folded away under a plain name. Half the words you want to write. Big enough for the hands and place they are in.
- If the next thing they do is ring, write or show somebody, the words or the page for that are there, ready to copy or print, holding only what its reader may see.
- What is recorded never changes or vanishes silently. Unknown is shown as unknown. What they said to leave stays left. Totals agree with what is under them.

When the owner reacts, list every single thing in the reply, asked or grumbled about, and do each one to the letter. Add nothing. Where they say it is too much, take away.

## 2. What earns, inside it

Do this once the owner likes the shape, or before handing over if there will be no more talk. Name the one number that is better if this works (money in, customers kept, hours, things not missed). Put the records of what people did and what came of it in the shape the top of `payoff.js` describes, and run `node payoff.js records.json --plan plan.json` to see what it finds. No records, or too few: invent nothing, say so, and go on. The script then spreads the first weeks' tries evenly and learns from what comes of them.

Then put `payoff.js` itself into the build (paste the file, unchanged) and let it choose, live:
- **Marks, in place.** `Payoff.week(...)` gives this week's few items, each with its action. Every item stays where the owner has it, on the first screen they already like; the chosen ones carry a plain mark and the action by its own name there, and rise to the top of the column, day or group they are in, unless the owner set the order (by date, by hand). **Never a list of its own, above, beside or instead of the thing**: that is what makes owners throw it out. Whatever else they have to do this week (a hearing, a promise, a delivery) keeps its place and is never hidden or outranked. If the page is a sheet or message, the action is written into the line it belongs to.
- **Why, if it helps.** At most eight words from the `why` it returns, said the way the owner would say it ("booked months ago, may have forgotten"), never "paid off before", never what it is not. Leave it out where a customer could read it or space is short. Say once, small, what the mark means. If the action is to ring or write, the words for it are there too; if the page already says something else about the item, make the two agree. No scores, percentages or estimates. If the page gives advice of its own, this replaces it, so it never says two things.
- **What came of it.** One tap for "did it", in words they use, where they already tick things off. Ask what came of it later, only when it can be known, and use what the build already records (paid, collected, booked) instead of asking again. Items the week passes by are saved as "nothing", with what came of them too: without those it cannot learn. Every new result goes into `past`, and the week is worked out again, so it gets better by itself. Kept on the device or in their file, with a copy to download.
- If the result is `weak` or `trying`, the mark says "worth a try" instead.

## 3. Check

Give the build, the request and `USE.md` to a fresh small agent that built none of it. It does the week from the build in a real browser (`play.js`) and writes `week.json`. Run `node payoff.js records.json --check week.json`. Under 80%, or a note about the wrong thing or trust: fix that and nothing else. Do this again after any later change to the build.

If the owner wants the earning part gone, tell them in one line what it is worth, and do as they say. When you hand over, say in two lines what it is, what it should add to their number, and that it learns from what they tap.
