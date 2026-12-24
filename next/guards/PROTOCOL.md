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
