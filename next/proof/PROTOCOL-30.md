# Test 30: is it the fix that helps, and does it hold on another product?

Written before the fixes were drawn and before anybody ran.

**Why.** In test 29 a hunter that was given a team's latest fix found 16 faults worth fixing where a reviewer of the same change found 4. But it was also free to search the whole code base. Somebody just as free, who is not shown the fix, may do as well. Then the fix is decoration.

**Fixes.** pydantic-ai, first-parent changes from 1 September to 31 October 2026 whose title begins with "Fix", "Stop" or "Correct" (that team rarely writes "fix"), which change Python in the product and a Python test. The first 16 in hash order.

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
