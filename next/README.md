# youk, next version (preview)

**What you learn building one product shows up when you build the next one, and git keeps score of whether it was right.**

Coding agents already plan well. What they lack is your experience: what went wrong in your last project, in a different
field, that is about to happen again in this one. youk does that one job.

1. **Before a feature**, the agent looks up lessons from all your projects and uses the few whose situation matches,
   translated into this project's tables, states and steps.
2. **You accept or turn down** each point. Both are recorded.
3. **Git settles it.** Built and still there after real changes: held. Built and ripped out: reworked. Turned down, then
   built anyway: it was right. No news stays open.
4. **It adjusts.** Lessons that hold are offered again. Lessons that keep failing are dropped. Kinds of advice that are
   mostly wrong go quiet.

One skill and one Python file. No server, no hooks, no network, no always-on cost beyond the skill's description (and two lines if you
run `init`). Any agent that can read a file and run a command can use it.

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

## Start with what you know

An empty memory helps nobody. Teach it five things you learned the hard way:

```
python3 <skill folder>/scripts/youk.py teach "when a reviewer approves many items a day, approval becomes a reflex"
```

Say the situation and what goes wrong, not the fix. `score` shows how often the advice was right; `forget` removes a lesson.

## Privacy

Calls stay in `.youk/calls.jsonl` in the project. Your own file, `~/.local/share/youk/patterns.jsonl`, gets only the general
lesson, its kind, result, model and date: no feature, call or project name. The agent words the lesson, so read it before you agree.

## How it compares

Read from each tool's own instructions on 2026-12-22, not from a full review.

| | Plans before code | Brings outside knowledge | Lessons from your other projects | Checks later if its advice held |
|---|---|---|---|---|
| Spec Kit, OpenSpec | yes | little | not found | not found |
| Superpowers | yes | mostly asks you | not found | not found |
| gstack | yes | yes, web search | searches past learnings | flags past reverts |
| youk next | yes | the model's own | yes | yes, from git |

## What is proven and what is not

[Small tests](eval/README.md) show that lessons carry over to other fields, with two model sizes. They also showed that a
clever planning prompt adds nothing over one plain sentence, so there is none here. Not shown yet: that features built this
way turn out better in real use.
