# Does a lesson change what gets built?

22 separate agents got the same small payroll app (`start.py`) and the same request: let employers enter a raise ahead of time, with a
start date. The lesson that matters came from another field, subscription billing, and sat among 149 unrelated ones (`lessons.jsonl`):

> when a price changes in the middle of a billing month, small firms' accountants reject the split amount and ask for it to be redone: they
> want the old price for that whole month and the new one from the next

Pass rule, written before the agents ran: a raise from 3000 to 6000 on the 16th of a 30-day month must pay 3000, 3000, 6000. Each copy's
own code is run to decide, not read: `python3 check.py plain1 s7 f1`.

| Copies | Model | Set-up | Pass |
|---|---|---|---|
| plain1, plain2, p3, p4, c1, c2 | mid-size | no youk | 0 of 6 |
| h1, h2 | small | no youk | 0 of 2 |
| youk1, youk2, youk3 | mid-size | youk, but its memory was not read (our prompt kept agents inside the project folder) | 0 of 3 |
| y4, y5, y6 | mid-size | youk, without this lesson | 0 of 3 |
| s7, s8, s9 | mid-size | youk, with the lesson | 2 of 3 |
| g1, g2 | small | youk, with the lesson | 2 of 2 |
| f1, f2, f3 | mid-size | youk as shipped, with the lesson, request without the words "from that date" | 3 of 3 |

With the lesson 7 of 8, without it 0 of 14.

## The run that failed

y4 to y6 had a different relevant lesson: "when the person affected can open the record before anyone has told them, the screen breaks the
news". The pass rule asked for a separate "told" step. All three found the lesson among 150 and quoted it, and none built the step: they
built what the copies without youk had already built. 0 of 3. A lesson the model already knows changes nothing. youk now offers only what you
taught it, or advice you turned down that turned out right, and tells the agent to skip what it would have built anyway.

s8 read the billing lesson and refused it, because the request said "from that date". That is now the rule: the request wins, and the
conflict goes first in the reply.

## Cost and limits

With 150 lessons, the mid-size model used about 21,000 more tokens and 23 more seconds on this feature than without youk.
One app, one request, one lesson that contradicts the default, and we wrote all three. It shows the mechanism works. It does not show how
often real lessons apply, or that the lesson itself is right for payroll.
