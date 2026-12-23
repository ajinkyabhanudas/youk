# youk

[![CI](https://github.com/ajinkyabhanudas/youk/actions/workflows/ci.yml/badge.svg)](https://github.com/ajinkyabhanudas/youk/actions/workflows/ci.yml)
[![License](https://img.shields.io/badge/license-MIT-22C55E)](LICENSE)

**Your coding agent builds what you ask. youk makes it also tell you what you may regret asking for.**

It is five lines of text. No server, no account, nothing to run.

## Try it

Paste this into `AGENTS.md`, or `CLAUDE.md` for Claude Code, and work as usual:

```
<!-- youk:start -->
Before writing code for a new feature, first ask yourself, as its product owner: who is worse off, what do people who never asked for it get by
default, where do customers differ too much for one rule, would something smaller do? Build in what keeps to the request; where a point goes against
the request, build the request. End the closing message with the one or two points about the people it affects that the owner is most likely to
regret, each with what you did or suggest. Never code, tests or setup there; if nothing qualifies, leave it out. No extra files or steps. Skip all
this for fixes, refactors and small edits.
<!-- youk:end -->
```

When the agent finishes a feature, its closing message carries one or two warnings about the people it affects. To stop, delete the lines.

## What you get

You ask: *post a message in the team's commits channel whenever somebody pushes to a branch.* Same model, same request:

> **Without youk:** It skips unregistered repositories, tags and pushes with no commits. Your code host still needs wiring to call it...

> **With youk:** Every work-in-progress branch will post, which may drown the channel. Consider a setting to announce only the default branch.

A real team shipped the first version and later limited it to the main branch, for that reason.

## Does it work?

We took 25 features that real product teams shipped and later changed or removed, and had agents build each one with and without youk:

| | Without | With youk |
|---|---|---|
| The problem was avoided, or you were warned | 25% | 67% |
| Extra work for the agent | | +9% |
| Useless warnings per feature | 0.32 | 0.27 |

A mid-size model with youk (72%) did better than a large one without it (40%).

**It depends on how you ask.** Those requests spelled the feature out. On 45 others that only stated a goal, youk went from 40% to 52%, and a plain
"review your work" note reached 48%, too close to call. So youk helps most when you already know what you want built, and that is the mistake.

youk passed this one test and failed nine others. [All of them are published](next/eval/field/README.md).

**Not proven:** AI models did the marking, and no outside user has judged the warnings yet. The apps were small. The gain is in what you are told, not in
better software.

## Who it is for

| Good fit | Poor fit |
|---|---|
| You decide what gets built and hand it straight to an agent | A product manager already questions each request |
| The people using your product are not like you: customers, staff, a community | You are the only user |
| You add features to something people already use | Fixes, refactors, libraries, throwaway scripts |

This is our best reading of the tests, not something users have confirmed. [How we are checking it](docs/value-plan/fit.md).

**Used it for a while?** [Tell us how the warnings did](https://github.com/ajinkyabhanudas/youk/issues/new?template=warning-result.md): useful, known or
useless. That is the evidence youk lacks.

## More

- [Give your agent your users, not more instructions](docs/evidence.md): what twelve tests point to, and it needs no youk
- [`next/`](next/README.md): a script that adds and updates the note, the Claude Code plugin, optional lessons across projects
- [150 product decisions that teams took back](next/eval/field/regrets.json), each with its public commit: test your own tool on them
- [youk classic](docs/classic.md): the first version, with servers, hooks and memory. Kept, but never shown to beat a plain agent

[Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
