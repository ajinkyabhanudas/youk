# youk, next version (preview)

**Your coding agent knows what everyone knows. youk gives it what only you know, in every project, and git keeps score of whether it was right.**

You learned in your billing product that small firms' accountants reject split months. Next year you build payroll. Your agent splits the
month, because that is the sensible default. With youk it does not, and it tells you why.

We tried exactly that. Of 14 agents without the lesson, none built what experience called for. Of 8 with it, 7 did.
[Method, code and limits](eval/trial/README.md), including the run where youk made no difference.

## What it does

1. **Before a feature**, the agent looks through the lessons from all your projects and uses the few whose situation matches.
2. **You decide.** Your request always wins over an old lesson. The agent tells you when they disagree.
3. **Git settles it.** Built and still there after real changes: held. Removed: reworked, with the commit. Turned down, then built anyway:
   it was right.
4. **It adjusts.** Advice that keeps failing is dropped. Kinds of advice that are mostly wrong go quiet.

One skill and one Python file. No server, no hooks, no network, no account, no telemetry. Any agent that can read a file and run a command can
use it.

## Install

Claude Code:

```
/plugin marketplace add ajinkyabhanudas/youk
/plugin install youk-next@youk
```

Any other agent: copy `next/before-you-build` into its skills folder. Then, in a project, to make agents use it unasked:

```
python3 <skill folder>/scripts/youk.py init        # two lines in AGENTS.md or CLAUDE.md; init --remove takes them out
```

## Your first five minutes

An empty memory helps nobody. Ask your agent to **"find lessons in this project's history with youk"**. It reads what you kept fixing or
built and undid, and proposes a few lessons with the commit behind each. Keep what is true.

Then add what git cannot know: "teach youk: when ..., ...". A good lesson passes one test: **would a good agent have got this wrong without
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

It costs about 21,000 more tokens per feature with 150 lessons, so it is wrong for small edits and skips them. The trial used one app and one lesson, and we wrote
both. Nobody has yet used it for months, which is when git's scoring starts to matter. "Held" means the code stayed, not that customers were happy.
