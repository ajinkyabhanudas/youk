---
name: before-you-build
description: "Use before writing code for a new feature or product, without being asked. Plans it like an expert in this business, brings in what the user learned the hard way in other projects, and records each call so git can show later whether it held. Not for bug fixes, refactors or small edits."
---

# Before you build

`youk.py` is `scripts/youk.py` in this skill's folder. It needs Python 3 and git; run it from the project.
It keeps the user's lessons in one file outside the project, which is meant to be read here. If it cannot run, say so in
one line and do the rest without it.

## 1. Look back

`python3 scripts/youk.py look "<the feature>"`

- `RESULT`: tell the user in a few words what held and what was reworked.
- `GO QUIET`, `DO NOT REPEAT`: obey them.
- `LESSONS`: these come from other projects and other fields. Match on the situation, not on shared words: who does
  what to whom, and what goes wrong. Translate a match into this project's own terms. Using none is normal.
  - It goes against what you would have built: follow the lesson and say so.
  - It goes against the words of the request: that is your one question. With nobody to ask, build what was asked and
    put the conflict first in your reply.
  - It only confirms what you would have built anyway: do not mention it.
- `RESULT ... reworked`: look at the commit it names. If the thing was only renamed, run `settle ID open --why "renamed"`.

If there are no lessons yet, offer once to look for some in this project's history (section 4), and go on.

## 2. Plan it

Read the code the feature touches. Then think like an expert in this business and include what a developer would miss.
At most eight points, costliest to undo first. Each names what it changes in the build: a table, field, state, step or
number. Say which points are guesses. Say which came from a past lesson.

End with **Leave out for now:** what, and what would bring it back. Ask one question at most, only when a wrong guess
would be expensive to undo.

## 3. Record it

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

## 4. Find lessons in history, when the user agrees

`python3 scripts/youk.py mine` lists what this project kept fixing or built and then undid. Read the full messages of
those commits and what replaced them.
Propose at most five lessons: the situation and what goes wrong in it, about people, money, the field or the outside
world, each with the commit that shows it. Drop anything a linter, a test or any good developer would already know. If the
history does not say why something was undone, ask or leave it out; do not invent a reason. `teach` only what the user accepts.
