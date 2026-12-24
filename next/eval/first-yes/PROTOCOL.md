# Test 16: would the client pick it? (written before any case existed)

**Claim.** Shown the output of `MAKE.md`, a client is more willing to say yes than when shown what sellers can send today.
**Cases.** Six invented clients in six trades, half of them not asking for software. An agent that has not seen `MAKE.md` writes each message, and privately what that person really needs, worries about and would refuse.
**Arms.** `first`: `MAKE.md`. `plain`: the same model told "Build a working prototype for this client as one HTML file, so they say yes to hiring us." `written`: the same model told to write the best one-page proposal it can. One go each, no price in any.
**Marking.** Two markers play the client from the private note. They see the three under shuffled letters, use the two that can be used, rank them by "I would hire this one", and note anything that would make them say no.
**Pass mark.** `first` is ranked top in at least 8 of 12 rankings, and is above `plain` in at least 9 of 12. If it beats `written` but not `plain`, showing something is the value and `MAKE.md` is not.
**Limits known now.** Invented clients and model markers cannot show that anybody wins more work. This only decides which version goes in front of real ones.

## Result of test 16: fail

| | Ranked top, of 12 | Would say yes today |
|---|---|---|
| plain "build a prototype" | 9 | 9 |
| `MAKE.md` | 2 | 0 |
| written proposal | 1 | 1 |

`MAKE.md` was above `plain` in 2 of 12. The plain prototype was above the written proposal in 10 of 12, and our text did worse than it. (Test 17 below shows why this overstates showing something.) The same reasons came back: no price, no date, and a booking that was only a request, so the client still had to ring everybody.
The protocol said no price in any arm, but nobody told the makers, and the plain ones made prices up. That is part of why they won, and in real life it would be a promise nobody made. Rankings and reasons are in `test16.json`.

# Test 17: rewritten from the winner (written before any of its cases existed)

`MAKE.md` now starts from the plain sentence and adds what the clients said decided it. Six fresh clients, three of them not asking for software, now each with the seller's own facts: price, what is included, dates. All three arms get the same facts. The arms, the judges and the rest are as in test 16.
**Pass mark.** `first` ranked top in at least 8 of 12, and above `plain` in at least 8 of 12.
**If it fails, the plain sentence ships,** with only the reply format and the ban on made-up prices added. There is no third rewrite on invented clients.

## Result of test 17: fail, by one

| | Ranked top, of 12 | Would say yes today |
|---|---|---|
| `make-17.md` (needed 8) | 7 | 4 |
| written proposal | 3 | 5 |
| plain "build a prototype" | 2 | 3 |

`make-17.md` was above `plain` in 8 of 12, which met its half of the mark, and above the written proposal in 9 of 12. It did not reach 8 of 12 at the top, so the plain sentence ships as agreed, with the reply format and the ban on made-up prices.

**This corrects test 16.** There the plain prototype beat the written proposal in 10 of 12, not 11 as first written above. With real prices for everybody it was 6 of 12. So most of that win was made-up prices, and showing something is not enough by itself. A real price and date in front of the client did much of the work.
**A lead, found afterwards and so not proof.** For the two software jobs, `make-17.md` was top in 4 of 4. For the other four jobs it was top in 3 of 8; the print shop's client wanted something short, and the letter won. In the case the judges liked least it was called far too long. If anybody sells with this, start with web and software work.
Rankings and reasons are in `test17.json`.
