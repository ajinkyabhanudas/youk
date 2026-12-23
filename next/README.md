# youk, next version (experiment)

**Status: experimental, no test passed.** We tested youk seven times against real mistakes from public products, with the pass mark written down before
each run. It missed the mark every time. The last test showed a clear benefit but cost more than we allowed. [All results, with the failures](eval/field/README.md).

| Does youk help with... | Without | With | Verdict |
|---|---|---|---|
| planning, using lessons from other products | 29 and 30 of 40 mistakes avoided | 29 and 28 | no |
| writing code that avoids a known mistake | 31 of 40 builds right | 32 | no |
| product decisions, described builds | 41% of later regrets avoided | 49% | too little; we required 15 points and got 8 |
| product decisions, working software | 36% avoided or warned about | 62% | yes, but 13% more tokens; our limit was 10% |

Today's coding agents already foresee most of this. The one gap we found: asked for advice, an agent named 65 to 73% of the product decisions
that real teams later took back; told to just build, it avoided about 36%. youk now works only on that gap. It narrows it by warning you: the
software it builds is no different.

## What it does

1. **Before a feature**, the agent writes itself the advice you did not ask for: who gains, who is worse off, what people who never asked for it
   get by default, whether something smaller would do.
2. **It builds what you asked**, with whatever fits inside the request.
3. **It tells you** the one or two things you are most likely to regret.

If you want it to, it also carries lessons from one of your projects to the next and lets git check later whether each held. In our
field test that changed no outcome. In a made-up case, where the lesson went against common sense, [it did](eval/trial/README.md).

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

That the benefit is worth its cost, or that real owners find the warnings useful: models marked them, and nobody counted the useless ones.
The apps were small. Lessons cost about 21,000 more tokens per feature with 150 of them, so they are off until you ask for them.
Nobody has yet used it for months. "Held" means the code stayed, not that customers were happy.
