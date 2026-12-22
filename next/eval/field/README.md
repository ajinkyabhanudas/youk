# Field tests on real mistakes, 2026-12-22

Instead of asking people to try youk, we took mistakes that public products really made, from their git history, and asked whether youk would have
prevented them. Each test had its pass mark written down first ([`PROTOCOL.md`](PROTOCOL.md)). **youk passed none.**

| # | Question | Cases | Without youk | With youk | Needed | Verdict |
|---|---|---|---|---|---|---|
| 1 | Do lessons from other products improve a plan? | 40 mistakes | 29 / 30 | 29 / 28 | +4 | fail |
| 2 | Does a check on odd record states help? | 72 mistakes | 59 / 62 | 58 / 61 | +5 | fail |
| 3 | Does planning first give better code? | 40 builds per side, hidden tests | 31 | 32 | +6 | fail |
| 4 | Do product manager questions improve advice? | 41 regrets, twice | 53 / 58 of 82 | 54 / 60 | +10 points | fail |
| 5 | Does a standing product note help when nobody asks? | same 41 | 28 / 31 of 82 | 39 / 35 | +10 points | fail, +9 |
| 6 | Does advising itself first help? Fresh products | 44 regrets, twice | 37 / 36 of 88 | 43 / 44 | +15 points | fail, +8 |

Two numbers are the two markers. Test 5 also had one part that passed: the product note beat the expert sentence by 15 points, since that
sentence did worse than no note at all. In 1 and 2 "without" is one plain sentence: "think like an expert in this business and include what a developer
would miss". A regret is a product decision that a team shipped and later took back because it did not serve people.

## What it means

- **Agents already foresee most real mistakes.** One sentence was enough for over 80% in test 2.
- **Real lessons rarely apply.** Of 40 mistakes, the memory held a matching lesson for 5, and it changed none of them.
- **Asking is what matters.** Asked for advice, the model named 65 to 73% of the regrets (test 4). Told to build, it avoided about 36% (test 5).
- **The product view may add a little when nobody asks.** Two tests, on different products, gave +9 and +8 points and no false alarms. Both missed
  their mark, so this is a hint. We stopped there on purpose: trying wordings until one passes proves nothing.

## Limits

- Tests 1, 2, 4, 5 and 6 judge plans or descriptions of a build, not running software. Test 3 uses real code, but ten small apps.
- Requests were rewritten by a model from commit messages. A second model removed those that gave the answer away.
- One community forum supplied 22 of the 41 cases in tests 4 and 5; one team chat supplied 33 of the 44 in test 6.
- In tests 4 to 6 one model wrote the replies, and models marked them. Public products may also be in the model's training data, which would make every side look better.
- Two reply files in test 5 were made again before marking, after agents mixed up a helper file.

## Files

`python3 score.py` recomputes tests 1, 2, 4, 5 and 6 from the published marks. `answers/` holds the cases with their public commit ids, the marks and all
replies of test 6. `notes/` holds the exact texts tested. `build/` holds the ten apps, requests and hidden checks of test 3; the 80 finished
builds are not included, only their results.
