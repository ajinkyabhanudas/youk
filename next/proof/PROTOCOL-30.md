# Test 30: is it the fix that helps, and does it hold on another product?

Written before the fixes were drawn and before anybody ran.

**Why.** In test 29 a hunter that was given a team's latest fix found 16 faults worth fixing where a reviewer of the same change found 4. But it was also free to search the whole code base. Somebody just as free, who is not shown the fix, may do as well. Then the fix is decoration.

**Fixes.** A Python agent framework, first-parent changes from 1 September to 31 October 2026 whose title begins with "Fix", "Stop" or "Correct" (that team rarely writes "fix"), which change Python in the product and a Python test. The first 16 in hash order.

**Two hunters, the same low-cost model**, 16 starting points, the code as it stood right after each fix, the whole code base open to both:

- *twins*: `twins.md`, word for word as in test 29, with the fix.
- *roam*: the text below, with only the names of the product files the fix touched, as the place to start. It is not told that there was a fix.

At most five claims each time. Only claims whose test `proof.py` itself sees fail twice count.

**Who decides.** As in test 29, word for word.

**It passes only if all hold:**

1. **Worth their time.** At least 60% of the twins' claims are worth fixing.
2. **The fix is what helps.** *twins* finds at least 5 more different faults worth fixing than *roam*.
3. **Often enough.** At least 6 of the 16 fixes lead to a fault worth fixing.

If 1 and 3 hold and 2 does not, hunting works and the fix is not the reason. We then say so and keep the simpler thing.

**Reported without a mark:** claims the team has itself put right by 30 December, tokens, overlap.

**Known weaknesses.** Python and easy to run, again. The sceptics are models. In test 28 this product gave a breaker 2 faults worth fixing in 24 changes: it is the harder ground of the two.

## What *roam* is told

> # Find what is broken here
>
> You get a code base and a few files in it as a place to start. Find real faults that live in the product now.
>
> 1. **Get to know it.** Read the files you start from, what calls them and what they call. For each, ask: what did the author believe that may not be so?
> 2. **List every place that could be wrong.** Search the whole code base: the same helpers, the same kinds of value, sibling classes, other formats, other ways in, copies of the same code. Eight to fifteen places, wherever they are.
> 3. **Try them.** Write small scripts or tests that call the real code in ordinary and awkward ways, and run them. Many at once is fine.
> 4. **Keep what truly breaks.** For each real fault write one test file that fails because of it and would pass if it were put right. Test what a user or caller would notice, not how the code is written inside. It must fail for the reason you give, not because of a wrong import, a missing package or your own mistake.
> 5. **Would they fix it?** Keep a fault only if somebody would meet it in ordinary use and it hurts. If comments, docs or tests say it is meant to be so, throw it away.
>
> What you could not make fail, leave out.

---

# Result: the fix is not what helps. Hunting is.

30 December 2026. Drawn: 16 of 80 fixes. Marks 1 and 3 met, mark 2 missed, and by a long way in the other direction. So the test fails as written, and the case we wrote down for that applies: hunting works, the fix is not the reason, keep the simpler thing.

| | twins (shown the fix) | roam (shown a few file names) |
|---|---|---|
| Claims, each with a test that failed twice | 18 | 30 |
| True, both sceptics | 18 | 30 |
| Worth fixing, both sceptics | 16 | 30 |
| Different faults worth fixing | 16 | **28** |
| Starting points that led to one | 10 of 16 | **16 of 16** |
| Claims whose test passes on the team's code of 30 December | 5 | **12** |
| Tokens | 1.01 million | 0.87 million |

Two faults were found by both.

**What needs no judge.** Twelve of *roam*'s 30 tests fail on the autumn code and pass today. For nine of them the commit where that changes names the very fault: *drop `extra_headers`/`extra_body` from `embedding_settings`* (a login header was written into traces), *Send the agent's `system_prompt` … to realtime sessions*, *Fix `thinking='minimal'` sending a `thinking_budget` that `gemini-2.5-flash-lite` rejects*. The other three changed with wider work. Half came within 18 days of our starting point; the last was that product's newest commit on the day we looked. The other 18 still fail, or can't run on today's code.

**Why it beats reviewing, as far as we can tell.** A new change holds few faults and has just been looked at by its author and a reviewer. The code around it holds years of them. In test 28, on this same product, checking 24 changes gave 2 faults worth fixing for 1.28 million tokens.

**What to doubt.**

- *roam* was the yardstick here and not the thing on trial. Its numbers need a test of their own, on a third product, before we lean on them.
- The sceptics said *fix* to 46 of 48; in test 29 they said it to 21 of 34. Either this product is richer or they were softer. What the team repaired itself is the firmer number.
- The starting points are files a team had just had to repair, which may be richer ground than most.
- A maintainer has a backlog. That a fault is worth fixing does not mean it is next.

**Departures.** One *roam* hunter listed the folder of fixes and saw twenty lines of one, against its instructions; the claim it kept for that fix is about another part of the product. Three of the older code bases needed a test plug-in we did not have; both sides ran there without the shared test set-up. `proof.py` at first dropped three of *roam*'s claims because it did not mark the test folder as a package. That was our fault; it is repaired, and dropped claims are now named. One further claim was dropped because its test passes. Early runs reached for AWS once with a made-up key (refused), and for two public hosts that the network here blocks. Commands were searched for history, newer versions and the web: none. Nothing was reported to the project.
