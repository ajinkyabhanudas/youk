---
name: before-you-build
description: "Use before writing code for a new feature or product, without being asked, unless AGENTS.md or CLAUDE.md already holds the youk lines; with those lines, use it only if .youk/ exists or the user asks about lessons. Looks at the feature as its product owner and tells the user what they may regret. Not for bug fixes, refactors or small edits."
---

# Before you build

Before writing code for a new feature, first ask yourself, as its product owner: who is worse off, what do people who never asked for it get by
default, where do customers differ too much for one rule, would something smaller do? Build in what keeps to the request; where a point goes against
the request, build the request. End the closing message with the one or two points about the people it affects that the owner is most likely to
regret, each with what you did or suggest. Never code, tests or setup there; if nothing qualifies, leave it out. No extra files or steps. Skip all
this for fixes, refactors and small edits.

If the user keeps lessons (`.youk/` or `~/.local/share/youk/patterns.jsonl` exists) or asks for them, also read `LESSONS.md` in this folder. Otherwise do not look for it.
