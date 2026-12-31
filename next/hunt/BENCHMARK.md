# Against the tools a team already runs

The fair question a head of engineering asks is not "are these real faults" but "wouldn't my scanner have caught them anyway?" So we took the faults each team went on to fix itself, and ran the free, widely-used analyzers on the very same old code, pointed straight at the files that held the bug.

**The ground truth.** Nine faults, across two products, that the teams themselves repaired in the weeks after our starting point of 30 September 2026. Each one we can point to by the commit that fixed it; one is a published security hole, CVE-2026-131164. No judge, no model opinion.

**What caught them**

| On the same 30 September code | pretix (4 faults incl. the CVE) | Hono (6 faults) |
|---|---|---|
| Bandit (Python security linter) | 0 | — |
| ruff, every rule on | 0 | — |
| Semgrep, official open rules | 0 | 0 |
| The project's own linter | — | 0 (`vp lint`, clean) |
| **hunt** | **4** | **6** |

Ruff did not stay quiet: on the three pretix functions that held the bugs it raised dozens of findings about line length, quote style, missing type annotations and docstrings, and nothing about the division by zero, the missing `return` that let a disabled account through, or the link that leaked the order secret. That is the gap. The tools a team runs today flag the shape of the code and miss what it does.

Not tested here, and the honest next step: CodeQL (its host is not reachable from this run) and the paid AI reviewers (CodeRabbit, Greptile, Copilot, Snyk Code). Those model-based reviewers are the ones that might catch a logic fault, and a benchmark against them needs accounts and network this run does not have. Semgrep here is its open community rules, not its paid deep-dataflow engine.

**How early.** Because each fault is tied to the day the team fixed it, hunt's value is a head start, not a maybe:

| | Days from our 30 Sep start to the team's own fix |
|---|---|
| Soonest | 16 |
| Median | 47 |
| Longest | 87 |

For the CVE that is a 51-day window in which the hole was known to us and still open in the shipping product. For a team, that is the number that turns into incident risk, support load and the cost of a fix made under pressure instead of in a quiet sprint.

**What this does and does not prove.** It proves that on real, later-confirmed faults, the static tools a team already pays nothing for caught none, and hunt caught them a median of seven weeks before the team did. It does not yet prove hunt beats a paid AI reviewer, and it does not prove every fault hunt lists is worth a team's time: on pretix only about half were ([test 32](PROTOCOL-32.md)). The benchmark is the reason to look; the ranking is the work still to do.
