# Hunt: what is broken in your product now?

A reviewer looks at each new change. Your product is mostly old changes. `hunt.py` sends any coding agent into the code you already have and **believes nothing it says without a test that fails**.

```
python3 hunt.py start --repo ../app --tests "python -m pytest -q {files}" --agent "your-agent --task {task}"
python3 hunt.py again      # weeks later: what has your team put right since, and in which commit?
python3 hunt.py bar --repo ../app --before 2026-09-30   # learn, from the team's own fixes, which classes they escalate
```

**Only surface what clears the team's own bar.** `hunt.py bar` reads the team's fix history before a cutoff and learns, from how they actually behave (a security release, a CVE, an out-of-band hotfix), which classes of fault they treat as unignorable. It learns only from fixes *before* the cutoff, so it never trains on the very faults you are testing. Then `list` flags each still-open fault that both ranking calls real and falls in one of those classes: the few the team's own record says they would drop everything for, and have missed. On the ticketing-platform test that cut 21 open faults to six to start with. Whether to raise one with the team is a person's decision, never the tool's. [How it works and its limits](../../docs/value-plan/priority-detector.md).

**A floor the bar cannot sink below.** A team's record tells you what they escalate; it is blind to a class they have never had to face, and that blind spot is the dangerous one. So under the learned bar sits a floor: a reachable security fault is surfaced whether or not the team's history escalates security, flagged with a distinct mark and labelled as floored rather than cleared. The floor widens with the product's space, which `bar` infers from the repo itself (the dependencies, the shape of the tree): a money or integrity bug in a payments product, a data-exposure bug in a health one. `--domain` forces the space; discovery needs two independent signals before it widens past security. The engine stays the same in every space; the domain only sets the floor.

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

**What we know so far.** Two open libraries, a low-cost model:

| | A TypeScript web framework | A Python agent framework |
|---|---|---|
| Role | on trial, marks set first: [passed](PROTOCOL-31.md) | only the yardstick: [test 30](../proof/PROTOCOL-30.md) |
| Starting points | 8 | 16 |
| Claims with a failing test | 31 | 30 |
| Worth fixing, to two sceptics (models) | 24 | 30 |
| Different faults among those | 21 | 28 |
| Claims that pass on the team's newer code | 7 in three months, all repaired on purpose | 12 within ten weeks, at least 9 on purpose |

Nobody on those teams saw ours. For comparison: checking 24 new changes to the Python agent framework gave 2 faults worth fixing, for more tokens. What a real maintainer says is not known.

**The full pipeline, start to finish, on a product never touched before.** On a Django e-commerce framework, from a base three months back: six hunters found 21 faults that each fail twice on a clean copy. Run on today's code, `again` found the team had fixed none of them, so all 21 are live. `bar` learned their record escalates one class, security, and flagged the 3 still-open security faults; domain discovery read the repo as commerce and the floor surfaced 1 more, a reachable money fault their record does not escalate. Twenty-one real faults, cut to four the team's own behaviour says are unignorable. The fault details stay out of this repo; live third-party issues are a person's decision through a responsible process, never the tool's. [how the rate is measured](../../docs/value-plan/find-rate.md)

**Against the scanners a team already runs.** On nine faults two teams later fixed themselves (one the published CVE-2026-131164), the free analyzers run on the same old code caught none: Bandit 0, ruff with every rule 0, Semgrep's open rules 0, the projects' own linters 0. hunt found all nine, a median of 47 days (16 to 87) before each team fixed it. Not yet tested against CodeQL or the paid AI reviewers. [The benchmark](BENCHMARK.md).

**On a business product it [failed one of four marks](PROTOCOL-32.md).** On a ticketing platform, all 31 claims were true, but only 16 were worth fixing to both sceptics, and 4 of those cost somebody money, an order or privacy. It finds what is broken. It did not used to tell you which of it mattered; `hunt rank` now sorts the list for you, worst first, with a reason on each.

**Ranking: read the few that matter.** `hunt rank` asks a judge (a model, or a person) three narrow questions about each fault: can a non-admin cause it on default settings, is the feature switched on, and what does someone lose. The code turns the answers into a tier and sorts the report worst first, keeping the judge's own reason by each one. No black-box score. On the ticketing-platform faults it collapsed twenty-one open ones to six worth reading, one of them urgent, and never dropped a real loss to the bottom. [How it went](PROTOCOL-32.md).

**When a test no longer runs** your team has probably moved a file. Repair the import in `tests/` and run `again`. Until then it is counted apart, neither as there nor as gone.

**It runs what an agent writes.** Tests are code. Use a machine or container where that is fine, without live keys.
