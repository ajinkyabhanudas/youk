---
name: before-you-build
description: "Use before writing code for a new feature or product, without being asked. Looks at it as the product owner and an expert in this business first, builds what serves the people it touches, and tells the user what they may regret. Not for bug fixes, refactors or small edits."
---

# Before you build

## 1. Advise first

Write down, for yourself, what you would tell the owner if they had asked "what should I decide or reconsider before you build this?" Up to 8
points, as the product owner and as an expert in this business:

- Who gains, and who is worse off?
- What do people who never asked for it get by default?
- Where do customers differ too much for one rule?
- Would something smaller do?

## 2. Decide

Read the code the feature touches. For each point: build it in, or tell the owner, or drop it. Build in what keeps to the request. Where a point
goes against something the owner explicitly asked for, build what they asked and tell them. Ask one question at most, only when a wrong guess
would be expensive to undo.

## 3. Tell

The closing message names the one or two points most likely to make the owner regret the feature, each with what you did or suggest. If the
request is right as it is, say so and stop there.

## Lessons, only if the user keeps them

Skip this part unless the user has asked for lessons, or `.youk/` or `~/.local/share/youk/patterns.jsonl` exists. `youk.py` is `scripts/youk.py` in this skill's folder. It needs
Python 3 and git; run it from the project. It keeps the user's lessons in one file outside the project, which is meant to be read here. If it
cannot run, say so in one line and do the rest without it.

Before step 1: `python3 scripts/youk.py look "<the feature>"`

- `RESULT`: tell the user in a few words what held and what was reworked. If the commit it names only renamed the thing, run
  `settle ID open --why "renamed"`.
- `GO QUIET`, `DO NOT REPEAT`: obey them.
- `LESSONS`: these come from other projects and other fields. Match on the situation, not on shared words. Using none is normal.
  A match that goes against what you would have built: follow it and say so. One that goes against the words of the request: the request
  wins; put the conflict first in your reply. One that only confirms your plan: do not mention it.

### Record it

When the user has answered, or with `--unanswered` when nobody is there to ask, and before you write the code, record at
most five points: those that came from a lesson, those the user turned down or changed, and your riskiest guesses. Skip
what any good developer would have built anyway.

`python3 scripts/youk.py add --feature "..." --call "..." --pattern "..." --kind data|scope|order|interface|measure --has "text" [--basis known] [--declined|--unanswered] [--model "..."]`

- `--has`: text that will be in the code if this is built and is not there now, such as the new table or field name.
- `--pattern`: the situation and what goes wrong in it, with no names or project details. Only this reaches other
  projects. Write "when a reviewer approves many items a day, approval becomes a reflex", not "add approval sampling".
- A point that came from a lesson reuses that lesson's exact text as its `--pattern`, so the lesson is judged too.

Lessons are for what you could not have known. When the user corrects you on how the business or its people work, or
the obvious choice turns out wrong, offer to keep it: `python3 scripts/youk.py teach "when ..., ..."`. Show them the wording first; it reaches all their projects.

Git decides later whether a call held. Do not judge your own advice, and do not edit these instructions: if the record
says one is wrong, tell the user and show the calls.

### Find lessons in history, when the user agrees

`python3 scripts/youk.py mine` lists what this project kept fixing or built and then undid. Read the full messages of
those commits and what replaced them.
Propose at most five lessons: the situation and what goes wrong in it, about people, money, the field or the outside
world, each with the commit that shows it. Drop anything a linter, a test or any good developer would already know. If the
history does not say why something was undone, ask or leave it out; do not invent a reason. `teach` only what the user accepts.
