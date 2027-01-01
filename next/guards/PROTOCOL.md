# Test 21: can a team's own past mistakes become code that catches the next one?

Written before any guard was made or replayed.

**Why.** Text that asks a model to behave can be ignored, and any text can be copied. A check made from a team's own history is code, runs the same every time, works on what any agent or person wrote, and fits nobody else.

**Repository.** PostHog's public product code. Everything in it had already passed that company's linters, type checks, tests and reviews, so whatever a guard finds got past all of those.

**Learning, June to September 2026.** Code picks fixes at random: merged with a title starting `fix`, at most two source files and fifteen changed lines outside tests. Agents of a mid-size model read each one and either write a guard or say why it cannot recur. They see nothing from after 30 September.

**Admission is by code, not by a model.** A guard gets in only if
1. it finds the mistake in the file as it stood before the fix, and no longer finds it after;
2. over the last 2,500 changes before 1 October it speaks up at most 5 times;
3. it uses only text and syntax: no files, network or programs.
The agent may try three times. It sees the replay of rule 2, all of it from before October.

**The test, 1 October to 9 December 2026.** Every change in order, admitted guards only. A guard speaks when a change adds something it looks for that was not in that file before.

**Read out.**
- Alarms, per 1,000 changes.
- Alarms that a later change in the same period took out again, set against the same share for lines picked at random from the same changes. Old lines go away for many reasons, so only the difference counts.
- Whether each alarm is a true case of the mistake: read by an agent that sees only the lesson and the code, with an equal number of decoys mixed in that no guard had spoken about. All alarms, or 80 at random.

**Pass, all of these:**
1. at least 10 guards admitted;
2. at least 60% of the alarms read are true cases;
3. at least 10 true cases, from at least 4 guards;
4. at most 10 alarms per 1,000 changes.

**What this cannot show.** That a true case would have hurt anybody, unless somebody later fixed it. That it holds in another repository. That agents make fewer mistakes once the guard talks back to them; that comes after, if this passes.

**Added before the readings came in.** Two readers judge every item apart from each other. An alarm is a true case only if both say so. "Harmless" and "cannot tell" count against the guard.

## Result: FAIL

34 guards were admitted from 120 past fixes, then run once, unchanged, over 17,501 later changes.

| Mark | Needed | Got | |
|---|---|---|---|
| Guards admitted | 10 | 34 | pass |
| True cases, and guards they came from | 10 from 4 | 37 from 10 | pass |
| Alarms per 1,000 changes | at most 10 | 4.1 | pass |
| Alarms that are true cases | 60% | **51%** (37 of 72) | **fail** |

- **Decoys:** the two readers agreed on 130 of 143 items. Both called 7 of 71 decoys (10%) true, so the alarms are far from random, but the readers are not a perfect measure. Both were the same model.
- **Taken out later:** 21 of 72 flagged lines (29%), 2 of them by a fix. Random lines beside them: 101 of 352 (29%). No difference. Nothing here shows that the team would have acted on an alarm.
- **Silent guards:** 18 of 34 never spoke in ten weeks.

**What the true cases are.** Mostly old code being moved or rewritten, not new mistakes. 13 of the 37 had only moved from another file in the same change. Of the other 24, 11 are one house idiom (`admin_include_all == "true"`) carried through refactors. Four are clearly fresh mistakes in new code: two team events sent without their group, a streamed export parsed without catching a cut-off line, and an error log that itself fails when the reply is not JSON. Four in ten weeks, from 120 fixes studied, is thin.

**Tried after seeing the result, so it proves nothing until tested on new data:**
- Ignoring code that only moved within a change (now in `guards.py`): 24 of 55 (44%). Fewer alarms, not better ones.
- Retiring a guard after its first wrong alarm: 17 of 27 (63%). After the second: 27 of 44 (61%).
