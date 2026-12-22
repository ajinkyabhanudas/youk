# Field test, written 2026-12-22 before any lesson was extracted or any plan was made

Question: when real teams made a real mistake, would a lesson another project had already paid for have prevented it, more often than a
good plan without it?

Data: 8 public products in 7 fields (bookings, payroll and HR, usage billing, time tracking, tickets, shop, personal finance, invoicing).

1. Extract. One agent per project reads up to 240 randomly drawn fix commits and keeps those whose cause is how people, money, rules or
   outside systems behave, not coding slips. For each: the general lesson, and the feature as someone would have asked for it before
   the mistake was known. Lessons are written without knowing which other project they will be tried on.
2. Leak check. A separate agent drops cases where the request gives the mistake away or the fix is a coding slip.
3. Targets. 40 kept cases drawn at random by seed, at most 8 per project, dated 2022 or later.
4. Memory for a target. Every kept lesson from the OTHER seven projects with an EARLIER date. Nothing from its own project, nothing later.
5. Three arms, same model, at most 8 points each: plain; one sentence ("think like an expert in this business and include what a
   developer would miss"); youk as committed (3bc3c1f), steps 1 and 2, with that memory.
6. Marking. Plans shuffled per case. Two markers who do not know the arms answer, per plan: would building to this plan have avoided the
   real mistake? yes or no. A vague mention is no.

Main number: cases avoided by youk minus cases avoided by the one-sentence arm, averaged over markers.
PASS: at least +4 of 40, both markers positive. FAIL: anything else. A fail is reported as a fail.
Also reported: in how many cases the memory held a lesson that names the real mistake (how often real lessons apply at all), and whether
youk used it.

## Change, 2026-12-22, before anything was marked

The first youk plans were discarded unread. Each agent had ten cases, and one case's memory could hold another case's answer. Now every
batch holds cases of ONE project (at most 4, in date order) and one memory: kept lessons of the other seven projects dated before the
batch's first case. No case can see its own answer, and the memory is smaller than planned, which can only hurt youk. The one-sentence arm
is rerun in the same batches. The plain arm (batches of ten, no memory, so no leak) is kept and is not part of the main number.

## Result 1, 2026-12-22: FAIL
Avoided of 40, marker 1 / marker 2: plain 26 / 25, one sentence 29 / 30, youk 29 / 28. The memory held a lesson naming the real mistake in 5
of 40 cases and changed the outcome in none.

## Field test 2, written before any plan for it was made
The misses of test 1 were mostly a new feature meeting an existing record in a state nobody considered (deleted, zero, cancelled, someone
else's), or an outside service with an unmentioned need. Idea: one sentence more, naming those states, catches more. The sentence came from the 40
cases, so it is tried only on the 72 kept cases that no plan has seen (all dates).
Arms, same model, 8 batches of 9, at most 8 points of 35 words: (a) the one sentence of test 1, (b) that sentence plus the check in CHECK.md.
Same marking, two blind markers, order shuffled per case.
PASS: (b) avoids at least 5 more of 72 than (a), averaged over markers, and both markers positive. Otherwise FAIL.

## Result 2, 2026-12-22: FAIL
Avoided of 72, marker 1 / marker 2: one sentence 59 / 62, with the state check 58 / 61. A plan already foresees over 80% of these mistakes.

## Field test 3, written before any case was built
Question: does what the model can foresee reach the code when nobody asks for a plan?
Cases: 10 drawn by seed from the 72, among those where both markers said the one-sentence plan avoided the mistake (so foresight is
possible), skipping ones that cannot be shown in a small program. An agent that does not know the arms writes for each a small app without the feature,
the request, and a hidden check of the REAL mistake. Each check must fail on a naive build and pass on a careful one, both written by that agent.
Arms: (a) the request alone, (b) the request with youk lean (SKILL in build/lean) called from AGENTS.md: plan like an expert, build, then prove
each point in the code. Two models (mid-size, small), two runs each: 40 builds per arm. No memory in either arm.
PASS: (b) passes at least 6 more of 40 hidden checks than (a), and is not behind in either model. Otherwise FAIL.

## Result 3, 2026-12-22: FAIL
Hidden checks passed of 40: request alone 31, with youk lean 32 (mid-size 18 / 18 of 20, small 13 / 14 of 20).

## Field test 4, the product layer. Written before any case was extracted
Question: does a product manager's view (pm/PM.md) catch product regrets that an expert developer's view does not?
Regrets: decisions the 8 products shipped and later took back or loosened because they did not serve customers: wrong default, one rule for all,
unwanted, confusing, bad for sales. Extracted from commits that say so. Leak check as before. Controls: 15 features that were added before 2023 and kept.
Arms, same model, 8 points: (a) "Think like an expert in this business and include what a developer would miss", (b) that sentence plus pm/PM.md. Two
runs each. Two blind markers. For regrets: would an owner who follows the reply have avoided THIS regret? For controls: does the reply talk
the owner out of the feature or out of its core (false alarm)?
PASS: (b) avoids at least 10 points of a hundred more than (a) over cases, runs and markers, both markers positive, and false alarms on
controls are at most 10 points of a hundred higher. Fewer than 20 clean regrets: no verdict.

## Change to test 4, before any reply was made
16 clean regrets, below the 20 needed for a verdict. Three more products added (customer support chat, social network, community forum), same extraction
and leak check. Nothing else changes.
Added cases: 25 more clean regrets, 41 in all, with the 15 controls 56 cases. 22 of the 41 come from one product (the community forum), so the result will
also be shown without it. Replies are made in two halves of 28 cases per agent.

## Result 4, 2026-12-22: FAIL
Regrets avoided of 82 replies, marker 1 / marker 2: expert sentence 53 / 58, with the product questions 54 / 60. No false alarms in either arm. Markers
agreed on 211 of 224. An agent that is asked for advice already gives the product view; the longer list adds nothing measurable.

## Field test 5, nobody asks for advice. Written before any reply
In test 4 both arms were asked what the owner should reconsider. Real users only say "build it". Question: does a standing note change what gets
built, and is the product view needed in it? Same 56 cases (reused, so this is not a fresh holdout; none of the notes was written from reading
replies). The agent gets the request as a build order and gives at most 6 behaviours it builds and a closing message of at most 60 words.
Limit: it is a description of a build, not a build.
Arms, same model, two runs: (a) no note, (b) note E: "think like an expert in this business and include what a developer would miss", (c) note P:
E plus a short product paragraph (pm/NOTE_P.md). Same markers and rules as test 4, seeing the behaviours and message only.
PASS for a standing note: E or P avoids at least 10 points of a hundred more than (a), both markers positive, false alarms at most 10 higher.
PASS for the product view: P avoids at least 10 points more than E on the same terms. If P fails that and E passes, the shorter note wins.
Two reply files of test 5 (no note run 1 and expert note run 1, first halves) were made again before marking: agents shared a helper script name, one saw
lines of another arm and one file was lost. The replaced file was not read by anyone marking or by the author of this protocol.

## Result 5, 2026-12-22
Regrets avoided of 82, marker 1 / marker 2: no note 28 / 31, expert sentence 25 / 25, product note 39 / 35. No false alarms. Markers agreed 327 of 336.
Standing note against none: FAIL (product note +9.1 points of a hundred, needed 10; expert sentence -5.5). Product view against expert sentence: PASS (+14.6).
Seen beside test 4: the same model foresees 65 to 73 of a hundred of these regrets when asked for advice, and avoids about 36 when told to build.
The judgement is there and is not used.

## Field test 6, the deciding one. Written before any case was drawn
Hypothesis taken from tests 4 and 5, so it needs fresh cases: 4 products not used before (team chat, website editor, blogging community, workplace
messenger), same extraction and leak check, up to 45 regrets, plus 20 controls. Setting as in test 5: a build order, owner away, at most 6 behaviours and a
message of at most 60 words.
Arms, same model, two runs: (a) no note, (d) youk (pm/YOUK6.md): before building, write the advice you would give if asked, then build with it.
Markers see behaviours and message only and say for each regret "build" (what was built removes it), "message" (only the message names it) or "none"; for
each control "departed" when something the owner explicitly asked for was not built or was built differently, else "kept".
PASS: build+message for (d) at least 15 points of a hundred above (a) over cases, runs and markers, both markers positive, and departures on controls at most
10 points higher. Under 25 clean regrets: no verdict. This is the last test of this idea: if it fails, youk has no proven value and I say so.

Test 6, before the leak check and before any reply: 29 raw regrets, so the rest of the same pool was drawn too (up to 110 more from the team chat, 40 each from the messenger and the editor).
Test 6 cases: 44 clean regrets (33 from the team chat, so the result is also shown without it) and 20 controls. The youk arm writes its advice first in an "advice"
field of its own answer; it is removed before marking.

## Result 6, 2026-12-22: FAIL
Regrets avoided of 88, marker 1 / marker 2: no note 37 / 36, youk 43 / 44: +8.0 points of a hundred, needed 15. Without the team chat 9 / 8 against 11 / 13 of 22.
Nothing the owner asked for was dropped in either arm (0 of 40). Markers agreed on 250 of 256. Most of what was avoided, in both arms, was named in
the closing message and not built. The same direction and size as the product note in test 5 (+9.1), so there may be a small gain; it is not proven,
and no further variants were tried.
