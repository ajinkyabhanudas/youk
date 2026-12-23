# Who youk fits, and how we will find out

2026-12-23. The product is now the five lines on the [front page](../../README.md).

## What the tests say

Tests 7 and 8 together, 65 cases (`python3 next/eval/field/score.py`). Share of problems avoided or warned about:

| | Cases | Without | With youk |
|---|---|---|---|
| Confusing: did not do what people expected | 19 | 32% | 76% |
| Too much noise | 9 | 17% | 53% |
| One rule or default, wrong for many | 13 | 31% | 60% |
| Clutter: few used it, all had to look past it | 13 | 25% | 52% |
| In the way: blocked people or let them do harm | 11 | 52% | 70% |
| Business software | 34 | 35% | 61% |
| Community and chat products | 28 | 24% | 65% |

- **It helped on every kind and both types of product.** The groups are small, so the order among them is not reliable.
- Most of the business cases come from test 7, which used a longer text than the one we ship.
- **It still misses what only use reveals:** a menu entry nobody clicks, or how accountants really work. It does not replace talking to users.

**Test 11 narrows this.** With requests that only state a goal, youk went from 40% to 52% on 45 fresh cases, and a general "review your work" note
reached 48%. Nearly all the gain came where the request itself was the mistake. It does not make the agent a better designer.

## What that means for the product

| Option | Decision | Why |
|---|---|---|
| Five lines where the agent already works | **this is youk** | agents miss these problems when nobody asks, and that is where the gain is |
| A tool you paste an idea into for critique | not built | asked for advice, plain agents already named 65 to 73%, and youk added 2 points |
| Lessons carried between projects | optional, off | changed 0 of 40 outcomes |
| A longer text, or a second agent that reviews the build | not built | test 10 and its follow-up: no better than the five lines |
| Servers, hooks and memory | kept as [classic](../classic.md), not offered first | never shown to beat a plain agent |

## Who we think it fits

**First: people who decide exactly what gets built and hand it straight to an agent**, for a product that others already use. Nobody stands between the idea and
the code, so nobody asks. **Second: freelancers and agencies**, who can pass the warning on to a client.

Both are guesses until people confirm them.

## How we will find out

1. **The owner first:** one real project, two weeks or 10 features. Mark every warning useful, known or useless.
2. **Then nine people:** three with their own product, three who build for clients, three engineers on a team without a product manager. Same count.
3. **Two weeks later, ask one thing:** are the lines still in your project?

A group fits if at least half its warnings were useful *and* at least two of the three kept the lines. Keeping them counts most: deleting them takes seconds.
If no group fits, youk is a good test set and not a product, and we say so.

These limits were set before anyone tried it. Nine people can show a clear miss, not prove a market.
