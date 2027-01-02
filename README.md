# youk

[![CI](https://github.com/ajinkyabhanudas/youk/actions/workflows/ci.yml/badge.svg)](https://github.com/ajinkyabhanudas/youk/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-blue)](LICENSE)

youk runs a coding agent back through code you have already shipped and keeps a reported fault only
when a test for it fails twice on a clean copy. It then ranks what is left against your team's own
history, so you read a short list instead of a pile.

It is a set of Python scripts over git. No server, no account, no API of its own. It drives whatever
coding agent you already use.

## Why

AI code reviewers read a pull request while it is open. After the change merges, nobody reads that
code again, and that is where shipped bugs sit. youk is pointed at the merged code, not the diff.

The catch with sending an agent hunting is that it invents problems. youk's answer is to trust
nothing the agent says on its own. Every claimed fault has to come with a test, and that test has to
fail twice on a fresh copy of the code before the fault is kept. A claim with no failing test is
dropped and recorded as dropped.

## Running it

You need Python, git, `make`, and a coding agent you can invoke from the command line. Clone the
repo, then from its root:

```
make doctor REPO=../your-app                                   # first: does a clean copy build and run?
make hunt   REPO=../your-app AGENT="your-agent --task {task}"  # an agent hunts for faults
make take                                                      # keep only what fails twice
make bar    REPO=../your-app BEFORE=2025-06-01                 # learn the team's escalation bar
make rank   ASK=1                                              # weigh each fault (a model answers)
make list                                                      # write found.md, worst first
```

`make doctor` is the one to run first. It builds a single clean copy, runs your `SETUP` if you pass
one, and checks your test command returns 0 for a passing test and 1 for a failing one, so a missing
dependency or database shows up in seconds instead of part way through a hunt.

`make` on its own prints every command. If your agent cannot be run from the command line, leave
`AGENT` off, hand the agent the task files yourself, then run `make take`. Tests can be in any
language, as long as they run one file at a time. The [full guide](next/hunt/README.md) covers the
flags, the setup hook for a database, and the limits.

## How the short list is built

`make hunt` points the agent at the whole product with no list of files to start from. For each
suspected fault it writes a test and runs it twice on a clean checkout. What survives goes through
four steps:

- **again** re-runs each kept fault on today's code and finds the commit where the team fixed it
  themselves. A fault the team later fixed is one that mattered.
- **rank** asks a judge three questions per fault: can a non-admin trigger it, is the feature on by
  default, and what does someone lose. It sorts by who is hurt and keeps the reason on each line.
- **bar** reads the team's fix history before a cutoff and learns which classes of fault they
  escalate to a security release. It flags the still-open faults in those classes.
- **floor** sits under the bar. A reachable security fault is surfaced whether or not the team's
  history shows they escalate it, because a class a team has never had to handle is the blind spot.
  The floor widens with the product's domain, read from the repo: payments add money and integrity,
  health adds data.

You get back a short list the team's own record says it cannot ignore, each line backed by a test you
can run.

## Evidence

Numbers here come from runs on open-source products. By policy the faults themselves, and the names
of projects with faults still open, stay out of this repo; we publish counts and classes only (see
[AGENTS.md](AGENTS.md)). The one exception is a fault that is already a published, fixed CVE, which is
public and safe to cite.

**Against the scanners a team already runs.** On nine faults that two teams later fixed themselves,
one of them the published CVE-2026-131164, the free analyzers run on the same old code caught none:
Bandit 0, ruff with every rule 0, Semgrep's open rules 0, the projects' own linters 0. hunt found all
nine, a median of 47 days (range 16 to 87) before each team's own fix. Not yet tested against CodeQL
or the paid AI reviewers. [The benchmark](next/hunt/BENCHMARK.md).

**A capable model is not the hard part.** Handed each whole file, a frontier model found 8 of the 9.
What hunt adds is aiming at a product with no file list, a failing test behind every claim, the
team's own history, and the ranking. Four passes of the cheapest model tier, unioned, found 9 of 9
for about $0.16 a review. [The model ladder](next/hunt/MODELS.md).

**It narrows.** On a ticketing platform, ranking cut 21 open faults to six worth reading, one of them
urgent. On a Django e-commerce framework, 3 of 21 faults cleared the team's own security bar and one
money fault was floored because the repo reads as commerce. A cheap survey of six products in
payments, ticketing and health found all six had a learnable bar. [How the rate is
measured](docs/value-plan/find-rate.md) · [the value model](next/hunt/VALUE.md).

## Who it fits

| Fits | Does not |
|---|---|
| Merged, shipping code nobody reviews again | Greenfield code a team still has in its head |
| Payments, ticketing, health, anywhere one latent fault is expensive | A throwaway script or a solo project |
| A codebase you are about to inherit, buy, or audit | |

## What is not proven

The clean end-to-end evidence is two products plus a six-product survey of the precondition. No buyer
has been asked to pay yet, so demand is read off the faults, not tested. Products whose tests need a
real database server could not be hunted in this environment. [The honest need
case](docs/value-plan/need.md).

## Also in here

youk started as a five-line note you paste into `AGENTS.md` so your agent warns you about product
regrets before it builds a feature. It is an earlier, smaller piece with thinner evidence, and its
field tests are published in full, passes and failures alike. Run `make eval` to recompute the
scores from the committed marks. [It is here](next/README.md).

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
