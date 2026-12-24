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

`MAKE.md` was above `plain` in 2 of 12. The plain prototype was above the written proposal in 11 of 12, so showing something is what wins, and our text made it worse. The same reasons came back: no price, no date, and a booking that was only a request, so the client still had to ring everybody.
The protocol said no price in any arm, but nobody told the makers, and the plain ones made prices up. That is part of why they won, and in real life it would be a promise nobody made. Rankings and reasons are in `test16.json`.

# Test 17: rewritten from the winner (written before any of its cases existed)

`MAKE.md` now starts from the plain sentence and adds what the clients said decided it. Six fresh clients, three of them not asking for software, now each with the seller's own facts: price, what is included, dates. All three arms get the same facts. The arms, the judges and the rest are as in test 16.
**Pass mark.** `first` ranked top in at least 8 of 12, and above `plain` in at least 8 of 12.
**If it fails, the plain sentence ships,** with only the reply format and the ban on made-up prices added. There is no third rewrite on invented clients.
