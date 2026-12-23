# Lessons, only if the user keeps them

`youk.py` is `scripts/youk.py` in this skill's folder. It needs
Python 3 and git; run it from the project. It keeps the user's lessons in one file outside the project, which is meant to be read here. If it
cannot run, say so in one line and do the rest without it.

Before you think about the feature: `python3 scripts/youk.py look "<the feature>"`

- `RESULT`: tell the user in a few words what held and what was reworked. If the commit it names only renamed the thing, run
  `settle ID open --why "renamed"`.
- `GO QUIET`, `DO NOT REPEAT`: obey them.
- `LESSONS`: these come from other projects and other fields. Match on the situation, not on shared words. Using none is normal.
  A match that goes against what you would have built: follow it and say so. One that goes against the words of the request: the request
  wins; put the conflict first in your reply. One that only confirms your plan: do not mention it.

## Record it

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

## Find lessons in history, when the user agrees

`python3 scripts/youk.py mine` lists what this project kept fixing or built and then undid. Read the full messages of
those commits and what replaced them.
Propose at most five lessons: the situation and what goes wrong in it, about people, money, the field or the outside
world, each with the commit that shows it. Drop anything a linter, a test or any good developer would already know. If the
history does not say why something was undone, ask or leave it out; do not invent a reason. `teach` only what the user accepts.
