# What hunt is worth, and the arithmetic behind it

This is a model a buyer can take to their finance team. Every number a team would argue about is theirs to set; we fill in a sourced default and show the formula. The only inputs we state as measured are the ones from our own runs, and they are marked *measured*.

We do not claim hunt prevents breaches, or that every fault it finds is one. We claim three narrower things and price each.

## What we measured (not assumptions)

- **It finds real faults.** On two products, hunt surfaced faults the teams themselves went on to fix, one of them a CVE. *measured.*
- **The free scanners missed them.** On nine such faults, Bandit, ruff with every rule, Semgrep's open rules and the projects' own linters caught none; hunt found all nine. [benchmark](BENCHMARK.md). *measured.*
- **A head start.** It surfaced them a median of 47 days (range 16 to 87) before each team fixed it. *measured.*
- **It sorts.** Ranking cut 21 open faults on one product to six worth reading, one urgent. [how](PROTOCOL-32.md). *measured.*
- **It is cheap to run.** A whole-product run was under one million model tokens, plus a few engineer-hours to read the result. *measured.*

## The three values, each with its formula

### 1. Triage saved — small, certain, every run

Without ranking a reviewer reads every fault to find the few that matter. With it they read the top tiers.

```
saved per run = (faults found − faults worth reading) × minutes to judge one × loaded $/minute
```

Worked, with our ticketing-platform run and the defaults below: (21 − 6) × 10 min × ($95/hr ÷ 60) = **about $240 a run**. Modest, and it recurs. It does not count the larger labour of finding these faults by hand in the first place, which we do not try to price.

### 2. Earlier detection — larger, contingent on the fault mattering

A fault hunt shows you today is one your team would otherwise meet later, if at all. For the share that would have become an incident, the value is the shorter time the hole stays open. We do not guess that share; the buyer sets it, and the break-even below makes the guess unnecessary.

```
break-even = yearly cost of running hunt ÷ cost of one incident you would rather avoid
```

With the cost of a run near a few engineer-hours and a few dollars of compute, and a published average incident in the millions (below), hunt pays for itself if it helps avoid **a small fraction of one incident across several years**. The 47-day measured head start is the lever: a known fault that is fixed seven weeks sooner is seven weeks it is not exposed.

### 3. The coverage gap — not a dollar line, a fact to weigh

"Your current scanners caught none of these nine real faults" is not added to the total, to avoid double counting. It is the reason the first two values are not already covered by tools you pay for.

## The defaults, and where they come from

| Input | Default | Source |
|---|---|---|
| Loaded engineer cost | $95 / hour | BLS benefits share (~30.8%) on the median wage, about $94/hr |
| Cost of one serious incident | $4.99M global, $11.5M US (average data breach, 2026) | IBM Cost of a Data Breach, via secondary coverage |
| Time a breach stays open | 247 days to identify and contain | same |
| Cost of a longer exposure | breaches over 200 days averaged $5.65M vs $4.32M under | same |
| Minutes to judge one fault | 10 | a placeholder; set your own |
| Faults per run, share worth reading | 21 and 6 | *measured* on one ticketing platform; yours will differ |
| Tokens per run | under 1,000,000 | *measured*; price them at your model's rate |

The incident figures are averages across industries and company sizes, drawn from secondary coverage of IBM's report rather than the report itself, and they describe data breaches, not every fault. Treat them as the order of magnitude for "one bad day", and replace them with your own if you have them. Sources are listed at the foot.

## What this does not say

- It does not say hunt would have stopped any particular incident. It says what shortening the exposure window is worth on average, and leaves the probability to you.
- It does not price faults that are real but harmless; ranking is what keeps those out of the sum.
- It is one model on two open-source products. Your faults, your costs and your rates are the ones that matter.

## Sources

- IBM Cost of a Data Breach 2026, as reported by [Security Boulevard](https://securityboulevard.com/2026/08/how-much-does-a-data-breach-cost-ibms-2026-report-puts-the-us-average-at-11-5-million/) and [databreachcost.com](https://databreachcost.com/report/2026).
- Loaded engineer cost: [Second Talent dev-cost calculator](https://www.secondtalent.com/tools/dev-cost-calculator/) (BLS-based) and [Axis Intelligence](https://axis-intelligence.com/software-developer-hourly-rates/).
