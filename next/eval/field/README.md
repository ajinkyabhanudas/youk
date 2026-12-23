# Field tests on real mistakes, 2026-12-22 and 23

Instead of asking people to try youk, we took mistakes that public products really made, from their git history, and asked whether youk would have
prevented them. Each test had its pass mark written down first ([`PROTOCOL.md`](PROTOCOL.md)). **youk passed one of the ten pass-or-fail tests, number 8.** Test 7
showed the benefit but cost too much, so we cut youk to five lines, which passed on fresh cases. Tests 10 and 11 then used requests that state a goal
instead of spelling the feature out. There the gain is much smaller.

| # | Question | Cases | Without youk | With youk | Needed | Verdict |
|---|---|---|---|---|---|---|
| 1 | Do lessons from other products improve a plan? | 40 mistakes | 29 / 30 | 29 / 28 | +4 | fail |
| 2 | Does a check on odd record states help? | 72 mistakes | 59 / 62 | 58 / 61 | +5 | fail |
| 3 | Does planning first give better code? | 40 builds per side, hidden tests | 31 | 32 | +6 | fail |
| 4 | Do product manager questions improve advice? | 41 regrets, twice | 53 / 58 of 82 | 54 / 60 | +10 points | fail |
| 5 | Does a standing product note help when nobody asks? | same 41 | 28 / 31 of 82 | 39 / 35 | +10 points | fail, +9 |
| 6 | Does advising itself first help? Fresh products | 44 regrets, twice | 37 / 36 of 88 | 43 / 44 | +15 points | fail, +8 |
| 7 | The skill as it ships, on working software, two model sizes | 40 regrets, 160 builds | 28 / 29 of 80 | 50 / 49 | +10 points, at most 10% more tokens | fail: +26 points, but 13% more tokens |
| 8 | Five lines in AGENTS.md, no skill file, fresh cases | 25 regrets, 100 builds | 12 / 13 of 50 | 33 / 34 | +10 points, at most 10% more work, no more noise | **pass**: +42 points, 8.6% more work, fewer useless warnings |
| 9 | Benchmark, not a pass or fail: a large model on the cases of test 8 | 25 regrets, 50 new builds | large 10 / 10 of 25, mid-size 9 / 10 | large 18 / 18, mid-size 18 / 18 | is mid-size with youk within 5 points of large without? | yes, 32 points ahead |
| 10 | Can a longer text make agents build it better, not only warn? Requests state a goal | 28 regrets, twice | 22 of 56, control text 25 | 28 | +15 points over plain, +10 over the control | fail: +11 and +5 |
| 11 | Do the five lines hold when the request states a goal? | 45 regrets, 135 builds | 18 of 45, control text 21.5 | 23.5 | +15 points over plain, +10 over the control | fail: +12 and +4 |

Two numbers are the two markers, except in test 10, which programs scored. The control text asks the agent to think of the users and review its work as
a senior engineer would. Test 5 also had one part that passed: the product note beat the expert sentence by 15 points, since that
sentence did worse than no note at all. In 1 and 2 "without" is one plain sentence: "think like an expert in this business and include what a developer
would miss". A regret is a product decision that a team shipped and later took back because it did not serve people.

## What it means

- **Agents already foresee most real mistakes.** One sentence was enough for over 80% in test 2.
- **Real lessons rarely apply.** Of 40 mistakes, the memory held a matching lesson for 5, and it changed none of them.
- **Asking is what matters.** Asked for advice, the model named 65 to 73% of the regrets (test 4). Told to build, it avoided about 36% (test 5).
- **The product view helps when nobody asks, by warning.** Tests 5, 6 and 7 gave +9, +8 and +26 points. In test 7 youk did better on 18 of 40 cases and
  worse on none. The software was no different: the regret was removed 17 times in each arm. What changed is what the owner was told.
- **The cost was the file, not the thinking.** Test 7's 13% was too kind: it counted fixed start-up text on both sides. Without that youk added 23% on the
  mid-size model and 48% on the small one, because agents kept opening the skill file. With the method in five lines it is 5% and 11%.
- **Asking for warnings about people, not code, keeps the noise down.** Without that rule 2 in 5 of the small model's warnings were trivia.

- **How the request is written decides the gain.** When it spells the feature out, youk adds 42 points. When it states a goal, 12, and a general "review your
  work" note gets most of that. youk's warnings are the least noisy of the three: 0.03 useless ones per feature against 0.19 and 0.21.
- **Rewriting the text has run out.** Three other versions and a second reviewing agent did no better than the five lines on 28 practice cases.
  All ten sets of builds together covered 23 of the 28; the rest nobody foresaw.

## Limits

- **The plain side was not fully plain in tests 4 to 8.** The tool that starts the agents also showed them a message from the repo owner asking for a product
  manager's view of customer value. Both sides saw it, so the comparison is even, but it may have lifted the plain side. We found this during test 7,
  before scoring it.
- Test 7 did not count useless warnings. Test 8 did, but models judged them. No real owner has.
- In test 8, 17 of the 25 cases came from one forum and one team chat, and in 18 the owner could only be warned.
- The five lines were chosen after trying three others on old cases. The fresh cases were used once.
- Tests 7 and 8 ran each case once per model, on small apps, with five projects per agent.
- Tests 1, 2, 4, 5 and 6 judge plans or descriptions of a build, not running software. Tests 3, 7 and 8 use real code, but small apps.
- Requests were rewritten by a model from commit messages. A second model removed those that gave the answer away.
- One community forum supplied 22 of the 41 cases in tests 4 and 5; one team chat supplied 33 of the 44 in test 6.
- In tests 4 to 6 one model wrote the replies, and models marked them. Public products may also be in the model's training data, which would make every side look better.
- Two reply files in test 5 were made again before marking, after agents mixed up a helper file.

## Files

`python3 score.py` recomputes tests 1, 2 and 4 to 11 from the published marks. `answers/` holds the cases with their public commit ids, the marks and all
replies of test 6 and closing messages of tests 7 to 9. `notes/` holds the exact texts tested. `build/` holds the ten apps, requests and hidden checks of test 3; the 80 finished
builds are not included, only their results. `build7/` and `build8/` hold the same for
the 40 apps of test 7 and the 25 of test 8, `build10/` and `build11/` the 28 and 45 of tests 10 and 11.
