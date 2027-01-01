# youk, next version

> youk's proven capability is **[hunt](hunt/README.md)**: it sends an agent through the code you already shipped and keeps a fault only when a test fails twice. Start there. This page is the smaller, earlier piece: a note that warns you before a feature is built.

**Before your coding agent builds a feature, it asks what your product owner would. Then it tells you the one or two things you may regret.**

Tested on 25 decisions that real product teams shipped and later took back, built as working software with and without youk (100 builds, two model
sizes, blind marking, pass mark written down first):

| | Without | With youk |
|---|---|---|
| The regret was avoided, or you were warned about it | 25% | 67% |
| Extra work for the agent | | +9% |
| Useless warnings per feature | 0.32 | 0.27 |

Those requests spelled the feature out. On 45 others that only stated a goal youk went from 40% to 52%, and a plain "review your work" note reached 48%.

**youk passed this one test and failed nine others**, and [all are published](eval/field/README.md). The gain is in what you are
told: the software it builds is no different. No real owner has judged the warnings yet.

### Which model do I need?

A mid-size model is enough for this. We had a large model build the same 25 cases:

| Regrets avoided or warned about | Without | With youk |
|---|---|---|
| Large model | 40% | 72% |
| Mid-size model | 38% | 72% |
| Small model | 8% | 62%, with twice the useless warnings |

The small model was marked in the test before, on the same cases. This is about noticing product regrets, not about who writes better code. When a new model comes out, rerun the test: it may need other words, or no youk.

## The other half: do your checks catch what hurts you?

[`proof/`](proof/README.md) takes the bugs your own history shows, replays the changes that let them in through your linter, scanner or AI reviewer, and counts what each one catches. On 21 real bugs from two open products a cheap AI reviewer caught 6 to 9, a rule-based linter none, and 12 got past everything. On 36 fresh ones it caught 7, or 10 when told to check what each change rests on. It shows the gap. Better instructions have not closed it, [twice](proof/PROTOCOL-25.md).

## What is broken in your product already?

[`hunt/`](hunt/README.md) sends your coding agent through the code you have, and keeps a claim only when its test fails twice on a clean copy. On Hono, a TypeScript web framework, a low-cost model found 21 different faults that two sceptics (also models) would fix, from 8 starting points. The team had put 7 of its 31 claims right by itself within three months. [Marks set first, all three met](hunt/PROTOCOL-31.md). On a ticket shop it [missed one mark of four](hunt/PROTOCOL-32.md): everything it found was true but only half was worth fixing, so `hunt rank` now sorts the list by who it hurts and reads down to six from twenty-one, the one urgent fault on top. On nine faults those teams later fixed themselves, the free scanners and their own linters caught none; hunt found all nine a median of 47 days earlier. [Benchmark](hunt/BENCHMARK.md).

## An example from the test

The owner asked: post a message in the team's commits channel whenever somebody pushes to a branch. The real team later limited this to the main branch,
because throwaway branches flooded the channel. Same model, same request:

> **Without youk:** ...It skips unregistered repositories, tags and pushes with no commits. Your code host still needs wiring to call it; verify request
> signatures there.

> **With youk:** ...Every work-in-progress branch will post, which may drown the channel. Consider a setting to announce only the default branch.

## What it does

1. **Before a feature**, the agent asks itself who is worse off, what people who never asked for it get by default, where customers differ too much
   for one rule, and whether something smaller would do.
2. **It builds what you asked**, with whatever fits inside the request.
3. **It tells you** the one or two things about the people affected that you are most likely to regret. No remarks about code.

If you want it to, it also carries lessons from one of your projects to the next and lets git check later whether each held. In our
field test that changed no outcome. In a made-up case, where the lesson went against common sense, [it did](eval/trial/README.md).

One skill and one Python file. No server, no hooks, no network, no account, no telemetry. Any agent that can read a file and run a command can
use it.

## Install

Any agent that reads `AGENTS.md` or `CLAUDE.md`: paste this into it. That is all of youk that was tested, and all most people need.

```
<!-- youk:start -->
Before writing code for a new feature, first ask yourself, as its product owner: who is worse off, what do people who never asked for it get by
default, where do customers differ too much for one rule, would something smaller do? Build in what keeps to the request; where a point goes against
the request, build the request. End the closing message with the one or two points about the people it affects that the owner is most likely to
regret, each with what you did or suggest. Never code, tests or setup there; if nothing qualifies, leave it out. No extra files or steps. Skip all
this for fixes, refactors and small edits.
<!-- youk:end -->
```

Or let the script add it, update it and remove it:

```
python3 next/before-you-build/scripts/youk.py init        # run it inside your project; init --remove takes it out
```

Claude Code can also install it as a plugin, for all projects at once. The same text then loads as a skill, a route we have not tested:

```
/plugin marketplace add ajinkyabhanudas/youk
/plugin install youk-next@youk
```

## Lessons, optional

Ask your agent to **"find lessons in this project's history with youk"**. It reads what you kept fixing or
built and undid, and proposes a few lessons with the commit behind each. Keep what is true.

You can add what git cannot know: "teach youk: when ..., ...". A good lesson passes one test: **would a good agent have got this wrong without
you?** If not, leave it out.

| Worth keeping | Not worth keeping |
|---|---|
| when a price changes mid-month, small firms' accountants reject the split amount | validate input before saving |
| when clinics share one login, "last edited by" means nothing | write tests first |

`score` shows how often the advice was right. `forget` removes a lesson.

## Privacy and safety

- Calls stay in the project, in `.youk/calls.jsonl`. Your own file, `~/.local/share/youk/patterns.jsonl`, gets the general lesson, its
  kind, result, model and date, never the feature or project name. The agent words the lesson, so read it before you agree, above all if you work
  under an NDA.
- A repository you clone cannot add to your lessons, and its text is printed as plain data. It can still say anything in its own files,
  as with any agent.
- It never runs stored text.

## How it compares

From each tool's own docs, read on 2026-12-22. "Not found" means not found in what we read, not that it does not exist.

| | How lessons are kept | Across your projects | Checks later against git |
|---|---|---|---|
| Claude Code memory | automatic notes | one repository | not found |
| compound-engineering | a command, into the repo | one repository by default, shared packs exist | not found |
| claude-mem | automatic, hooks and a local service | not found | not found |
| everything-claude-code, learning v2 | automatic, hooks | project, with a global option | confidence from your corrections |
| youk next | you approve each one | yes | yes |

Want a full record of past sessions? Use one of the others; youk works beside them. It keeps a handful of things worth knowing, and
finds out which were true.

## What is not proven

That real owners find the warnings useful: models marked them, also for usefulness. The apps were small. 17 of the 25 cases came
from one forum and one team chat. In 18, no build could avoid the regret, so a warning was the best possible result. Both sides had also been shown
a message about customer value. Lessons cost about 21,000 more tokens per feature with 150 of them, so they are off until you ask for them.
Nobody has yet used it for months. "Held" means the code stayed, not that customers were happy.
