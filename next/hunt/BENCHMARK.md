# Against the tools a team already runs

The fair question a head of engineering asks is not "are these real faults" but "wouldn't my scanner have caught them anyway?" So we took the faults each team went on to fix itself, and ran the free, widely-used analyzers on the very same old code, pointed straight at the files that held the bug.

**The ground truth.** Nine faults, across two products, that the teams themselves repaired in the weeks after our starting point of 30 September 2026. Each one we can point to by the commit that fixed it; one is a published security hole, CVE-2026-131164. No judge, no model opinion.

**What caught them**

| On the same 30 September code | ticketing platform (4 faults incl. the CVE) | TS web framework (6 faults) |
|---|---|---|
| Bandit (Python security linter) | 0 | n/a |
| ruff, every rule on | 0 | n/a |
| Semgrep, official open rules | 0 | 0 |
| The project's own linter | n/a | 0 (`vp lint`, clean) |
| **hunt** | **4** | **6** |

Ruff did not stay quiet: on the three functions that held the bugs it raised dozens of findings about line length, quote style, missing type annotations and docstrings, and nothing about the division by zero, the missing `return` that let a disabled account through, or the link that leaked the order secret. That is the gap. The tools a team runs today flag the shape of the code and miss what it does.

Semgrep here is its open community rules, not its paid deep-dataflow engine, and CodeQL's host is not reachable from this run. The paid AI reviewers (CodeRabbit, Greptile, Copilot, Snyk Code) are a different question, taken up below. CodeQL stays untested.

**How early.** Because each fault is tied to the day the team fixed it, hunt's value is a head start, not a maybe:

| | Days from our 30 Sep start to the team's own fix |
|---|---|
| Soonest | 16 |
| Median | 47 |
| Longest | 87 |

For the CVE that is a 51-day window in which the hole was known to us and still open in the shipping product. For a team, that is the number that turns into incident risk, support load and the cost of a fix made under pressure instead of in a quiet sprint.

**What this does and does not prove.** It proves that on real, later-confirmed faults, the static tools a team already pays nothing for caught none, and hunt caught them a median of seven weeks before the team did. It does not prove every fault hunt lists is worth a team's time: on the ticketing platform only about half were ([test 32](PROTOCOL-32.md)). The benchmark is the reason to look; the ranking ([how](PROTOCOL-32.md)) is how you read the result.

---

# Against an AI reviewer, and where the moat actually is

The paid reviewers (CodeRabbit, Greptile, Copilot, Snyk Code) are themselves language models reading code, so the honest question is not "AI or not" but "what does hunt add over a model that reviews code?" We could not sign up for, pay, or contact those products, so we ran the fair proxy: we gave a capable model each whole file that held one of the nine faults, with neutral filenames and no hint of what to look for, and asked it to review for genuine bugs, the way a reviewer comments on a pull request.

**It found eight of the nine.** Pointed straight at the file, the model named the missing `return`, the division by zero, the boolean attribute rendered as text, the streamed script missing its nonce, and the rest. It missed one (an SSE response blocked by the ETag middleware), flagging a different real ETag bug in the same function instead. So the conclusion is blunt and worth saying plainly:

**The model is not the moat. The intelligence to see these faults is commodity.** What hunt adds is everything around the model, and it is exactly what a diff-time reviewer product does not give you:

1. **It points itself.** The test above handed the model the eight files that held the faults. In a real product that is the whole problem: nobody knows which eight of five thousand files carry a latent fault. hunt sends an agent into the product to find them, with no list.
2. **Proof, not opinion.** The reviewer produced 41 findings across the eight files, having run none of them. On the one large file it raised 17; hunt had kept 4 there, the ones a test actually failed on, twice. The other findings are unverified: some real, some not, and separating them is manual work. hunt only ever ships a fault a failing test backs. That is the answer to the well-known noise of AI review.
3. **The signals a comment cannot carry.** hunt marks which faults the team themselves later fixed (the strongest possible sign a fault mattered), and ranks what is left by who it hurts. A review comment has neither.
4. **Scope and timing.** A PR reviewer reads a diff at the moment a change is proposed. These faults were already merged and shipping; there was no open pull request, so the product would never have been invoked on this code at all. Whole-file review, which we used, is a generous ceiling the products do not reach for code already in production.

**What this does and does not prove.** It proves the detection itself is not special: a good model pointed at the right file matches hunt finding for finding. It proves the opposite of a weakness, correctly read: hunt's value is autonomous coverage of a whole product and an executable test behind every claim, not a cleverer model. It does not measure those products directly (we ran a stand-in model, not CodeRabbit or Greptile), and it does not put a number on how many of the reviewer's unverified findings were false, only that they were unverified, which is the cost hunt removes.

If the detection is commodity, the next question is whether you need a premium model at all. You do not: a few passes of the *cheapest* model, unioned, found all nine, for about a tenth of one frontier pass. [The model ladder and the cost](MODELS.md).
