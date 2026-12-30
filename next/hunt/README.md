# Hunt: what is broken in your product now?

A reviewer looks at each new change. Your product is mostly old changes. `hunt.py` sends any coding agent into the code you already have and **believes nothing it says without a test that fails**.

```
python3 hunt.py start --repo ../app --tests "python -m pytest -q {files}" --agent "your-agent --task {task}"
python3 hunt.py again      # weeks later: what has your team put right since, and in which commit?
```

Python and git, no packages. Any agent, any model, any language whose tests run one file at a time. No agent on the command line? Leave `--agent` out, hand it the task files, then run `hunt.py take`. For TypeScript add `--named NAME.test.ts --at src --setup "ln -s {repo}/node_modules node_modules"`.

**Who does what.**

| | |
|---|---|
| Where to start | Code: the files of your team's latest fixes. Or you, with `--from`. |
| What might be wrong | The agent, told [this](hunter.md). It may suspect anything, anywhere. |
| Is it true? | Code: its test must fail twice on a clean copy. What does not is dropped, and named. |
| Does it matter? | You. `found.md` has one line for each fault and the test that shows it. |
| Did it matter? | Your own history: `again` finds the commit where the test began to pass. |

An unfinished hunt is never counted as a clean one, and each hunter is told what is known already.

**What we know so far.** On pydantic-ai, with a low-cost model and 16 starting points, this way of working made 30 proven claims about 28 different faults. Two sceptics, also models, would have fixed all of them. The team itself put 12 right within ten weeks without having seen ours, at least 9 of them on purpose. Checking 24 new changes on the same product gave 2 faults for more tokens. That was one product, and hunting was the yardstick there and not the thing on trial: [all of it, with the doubts](../proof/PROTOCOL-30.md).

**It runs what an agent writes.** Tests are code. Use a machine or container where that is fine, without live keys.
