# youk

[![CI](https://github.com/ajinkyabhanudas/youk/actions/workflows/ci.yml/badge.svg)](https://github.com/ajinkyabhanudas/youk/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-22C55E)](LICENSE)

**A reviewer reads each new change. Your product is mostly old code nobody reads again. youk sends a coding agent back through the code you already shipped and keeps a fault only when a test fails twice to prove it.**

No server, no account. Python and git. Any agent, any model.

## The gap it fills

Paid AI reviewers read a pull request the moment it opens. Once a change is merged, nobody looks at it again, and that is where live bugs sit. On django-oscar, an open e-commerce framework, youk went through code that had been merged and shipping for months and found 21 faults, each with a test that fails. Every one is still open today.

## What it does

`hunt` sends any coding agent into the product you have, with no list of files to start from. For each fault it suspects, it writes a test and runs it twice on a clean copy. A claim with no failing test is thrown away and named. Then four steps turn a pile into a short list:

- **`again`** runs what it found on today's code and names the commit where your team fixed each one themselves, the strongest sign a fault mattered.
- **`rank`** asks a judge three narrow questions per fault (can a non-admin trigger it, is it on by default, what is lost) and sorts the list by who it hurts, worst first, keeping the reason on each line.
- **`bar`** learns from your team's own fix history which classes of fault you escalate to a security release, and flags only the still-open faults that clear that line: the few your own record says you would drop everything for, and missed.
- **the floor** sits under the bar. A reachable security fault is surfaced whatever your history shows, because the class a team has never had to face is the dangerous blind spot. The floor widens to the product's space, inferred from the repo itself: payments add money and integrity, health adds data.

What you get back is a short list your own record says you cannot ignore, each line backed by a test you can run.

## Does it work

On nine real faults that two teams later fixed themselves (one a published CVE), run against the same old code:

| | Faults caught |
|---|---|
| Bandit, ruff with every rule, Semgrep open rules, the projects' own linters | **0 of 9** |
| youk | **9 of 9**, a median of 47 days before the team's own fix |

Three more results, each with its working:

- **Detection is commodity; the harness is the moat.** A capable model handed each whole file found 8 of 9. What youk adds is pointing itself at a whole product with no file list, a failing test behind every claim, your own history, and the ranking. A diff-time reviewer gives none of these. [benchmark](next/hunt/BENCHMARK.md)
- **It runs on the cheapest model.** Four passes of the cheapest tier, unioned, found 9 of 9 for about $0.16 a review, against roughly $1.60 for one frontier pass. Recall comes from sampling a cheap model, precision from running the test, so the model never has to be the expensive one. [the model ladder](next/hunt/MODELS.md)
- **It narrows to what matters.** On pretix, a ticket shop, ranking cut 21 open faults to six worth reading, one urgent. On django-oscar, 3 of 21 cleared the team's own security bar, and 1 money fault was floored because the repo reads as commerce. Across six acute-domain products, all six had a learnable bar. [how the rate is measured](docs/value-plan/find-rate.md)

## Run it

```
cd next/hunt
python3 hunt.py start --repo ../your-app --tests "python -m pytest -q {files}" --agent "your-agent --task {task}"
python3 hunt.py take     # believe nothing: keep only what fails twice on a clean copy
python3 hunt.py bar  --repo ../your-app --before <a date a few months back>
python3 hunt.py rank     # writes the questions; answer them, or --ask a model, then:
python3 hunt.py list
```

No agent on the command line? Leave `--agent` out, hand an agent the task files, then run `take`. Any language whose tests run one file at a time. [Full guide and limits](next/hunt/README.md).

## Who it is for

| Good fit | Poor fit |
|---|---|
| Merged, shipping code nobody reviews again | Greenfield a team fixes its own edge cases in within a sprint |
| Acute domains: payments, ticketing, health, anything where one latent fault is expensive | A throwaway script or a solo project |
| A codebase you are about to inherit, buy, or audit | |

## What is not proven

One clean end-to-end product (django-oscar) and a yardstick product (pretix), plus a six-product survey showing the precondition holds. No buyer has been asked yet, so demand is inferred from faults, not tested with someone who would pay. A database-backed test suite needs an environment its tests can run in. [the honest need case](docs/value-plan/need.md) · [the value model a buyer can check](next/hunt/VALUE.md)

## Also in here

youk began as a five-line note you paste into `AGENTS.md` so your agent warns you about product regrets before it builds a feature. It is a smaller, earlier piece with thinner evidence, and its field tests are published in full, the wins and the misses alike. [It is here](next/README.md).

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
