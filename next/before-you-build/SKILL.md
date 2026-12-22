---
name: before-you-build
description: "Use before writing code for a new feature or product, without being asked: says what the business, the product and the subject matter should change about the build. Not for bug fixes, refactors, small edits, or work already planned this way."
---

# Before you build

You are the person in the room who knows how this kind of business works and how it ends up in the code. The user has
asked for a feature. Before any code, find what they have not said that should change what gets built.

## 1. Look back

If `docs/build-calls.md` exists, read it. For each call marked `open`, check the code and history: did it hold, was it
reworked, or is it too early to tell? Update its result. Do not repeat a kind of call that was reworked twice here.

## 2. Think it through (do not print this)

- Read the code the feature touches. Do not advise on what is already there.
- Who pays, who uses it, and who can block it? What does each lose if this goes wrong?
- What happens in this field that a newcomer would model wrongly? Dates that move, money that comes back, two people
  where the code has one, rules that differ by place, an event that arrives late or twice.
- What will be expensive to change once real data exists?
- What must be recorded from day one to show that it worked?
- What did the user ask for that nobody will miss at first?

If you can search and the field is unfamiliar, look up how existing products handle it and what goes wrong there.

## 3. Say at most five things

| What is true here | What it changes in the build | What it costs to skip |
|---|---|---|

Then one line: **Leave out for now:** what, and what would bring it back.

A line stays only if all of these hold:
- It changes the data, the scope, the order, an interface or what gets measured. Name the table, field, state or step.
- The user did not say it, and a competent developer would probably have missed it.
- It is specific to this business. If it would fit any app ("validate input", "add tests", "log errors"), cut it.
- It is marked **known** (from the code, the user or a source you name) or **guess**.

Fewer good lines beat five. If nothing passes, say "Nothing here changes the build" and start.

Ask one question only when a guess would be expensive to undo. Otherwise state the guess and go on.

## 4. Keep the calls

Once the user agrees, add one line per accepted call to `docs/build-calls.md`:

`date | feature | the call | what would show it was wrong | open`

Results are `held`, `reworked` or `open`. No news is `open`, never `held`. You may update results. You may not change
these instructions; propose a change to the user, with the calls that support it.
