# Do four standing rules save the owner from steering? (written 2026-12-23, before the rules were in use)

**Baseline:** in 70 replies to agent reports, taken from five past sessions, 12 changed the direction: 17%, about 1 in 6 (one reply was recorded twice; without it, 11 of 69).

**Trial:** the owner puts [`rules.md`](rules.md) in `~/.claude/CLAUDE.md` and works as usual. After 50 replies:

1. `python3 count.py --since DATE --out sheet.md` makes the sheet on the owner's own computer. The owner labels nothing.
2. An agent that did none of the work marks each reply:
   - **D**, disputes or changes the direction: wrong goal or approach, missing the point, too narrow, work that should not be done, or a step the owner should not have had to do or ask for
   - **S**, a small correction inside the same direction
   - **C**, agrees, answers, asks for information or moves on. If unsure between D and another, not D.

**PASS:** at most 8% D, 1 in 12 or fewer. **Otherwise the rules are dropped.** They are not reworded and retried on the same count.

**Limits.** One owner, no comparison group: other projects or a newer model could move the number too. The rules came from these same sessions, so only new ones count. Fifty replies
is few: with no real change, about 1 time in 18 the count would still come out at 4 or fewer. The baseline came from cloud copies of the sessions; the count reads the local files.
