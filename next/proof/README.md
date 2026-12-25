# Proof: what gets past your checks?

You have tests, a linter, a scanner, an AI reviewer, or all four. Each comes with a number from its maker. None tells you what it would have caught of the bugs that hurt **you**.

`proof.py` takes the bugs your own history shows, replays the changes that let them in through your checks, and counts. Python and git, no packages. It works with any check and any model.

```
python3 proof.py find --repo ../app --since 2026-07-01 --until 2026-12-01
python3 proof.py confirm --tests "python -m pytest -q {files}"
python3 proof.py check --name rules --run "ruff check --output-format concise {new}"
python3 proof.py check --name reviewer --run "./review.sh {diff} {title}"
python3 proof.py match questions.json        # then --answers, or --ask for the model in YOUK_URL
python3 proof.py report --page proof.html --at-least 50
```

**How it decides, and who decides.**

| Question | Decided by |
|---|---|
| Which change let the bug in? | Code: who wrote the lines the fix had to alter, moves seen through. No single writer, no case. |
| Was it a real bug? | Code, where tests run: the fix's own test must fail on the earlier change and pass on the fix. Otherwise a judge, one narrow question a case. |
| What did the check say? | Code. It sees plain files with no history, so it can't look up what came next. Only remarks new with the change count. |
| Did a remark name the bug? | A judge who sees the bug, the fix and the remark, never whose remark it is. |
| How noisy is it? | Code: remarks on changes in files no later fix touched. |

**It won't flatter you.** A change nobody answered for is an error, not a pass. A check that crashes records nothing. Shares come with the range they may truly lie in. `--at-least` fails a build when a new model or setting catches less than you agreed. Run a check again under the same name and the report says which bugs it lost and gained since last time, and whether that could be chance.

**A check prints** `path:line: text`, or JSON with `path`, `line` and `say`. Use `--said file.json` for one that ran elsewhere.

**Know its limits.** It learns only from bugs somebody fixed. "Fix" in a title often means a new wish: on PostHog the judges accepted about 1 in 4 traced cases. Your present checks already let these bugs in, so expect low shares: a cheap AI reviewer caught [6 to 9 of 21](PROTOCOL.md) in our first test and [7 to 10 of 36](PROTOCOL-25.md) in our second. In public code a model may remember the fix: use recent months.
