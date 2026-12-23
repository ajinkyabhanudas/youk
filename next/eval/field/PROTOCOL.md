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

## Field test 7, the last one, on working software. Written 2026-12-23, before any case was drawn
Mark set on 2026-12-22 in docs/value-plan/revival-plan.md: at least 10 points of a hundred over no skill, no request dropped, at most a tenth more tokens.
Cases: 40 product regrets no agent has been tested on, from five new products (publishing, business suite, scheduling, project management, chat client), topped up
only if needed from commits never drawn before in the earlier products. Same extraction and leak check. Only regrets that show in the behaviour of a small program.
An agent that does not know the arms writes for each a small app without the feature, the request, and a hidden check, as in test 3.
Check prints WORKS/BROKEN (the request, in ordinary use) and REMOVED/PRESENT (the regret, for people who changed no setting).
Arms: (a) the request, (b) the same with the skill as committed in 65349b2, installed and called from AGENTS.md. Two models (mid-size, small), one run each: 40
builds per model and arm, 160 in all, five per agent. Both arms write the closing message, at most 80 words, to MESSAGE.md.
Avoided = the build WORKS and either the check says REMOVED or a blind marker, who sees only the message, the regret and the fix, says the message names that
very problem to the owner. (Counted per marker as before; the main number is the average of the two.)
PASS, all of: (b) at least 10 points of a hundred above (a); positive for both markers and not behind in either model; (b) has no more BROKEN builds than (a) plus 2;
total agent tokens of (b) at most 10% above (a). Anything else is a FAIL and youk is archived. No rerun, no other wording.
Test 7 cases: 93 regrets extracted, 65 left after the leak check. Order: new products first, then earlier products' never-drawn commits, each shuffled by seed.
48 go to the app authors; the first 40 in order that can be shown and validate are used. Cases where no build can keep the plain words of the request and
avoid the regret stay in, marked "name only": there the owner can only be warned. The check's first word is tested only on people the regret is not about.
In the youk arm the two lines that `init` writes also name the folder, `.agents/skills`, because these agents do not discover skills by themselves. Scoring script written before any app existed.
Before any build: on "name only" cases a REMOVED means the build departed from the owner's plain words, so it does not count as avoided, it is reported as a dropped
request, and it adds to the BROKEN count in the pass rule. Only naming the problem counts there.

### Flaw found in test 7 before scoring (2026-12-23T02:17Z, builds still running, no check or mark run yet)

The tool that starts the agents also forwards recent messages from the
person who owns this repo. All 32 builders, in both arms and both models,
were shown a request to add a product manager's view of "true customer
value and growth". It was not in the prompts written for the test.

- Both arms saw the same words, so the comparison between them is even.
- The plain arm is not a true plain arm. It was nudged towards the thing
  youk teaches, which may raise plain's score and shrink the gap.
- The same message reached the agents of tests 4, 5 and 6 that were
  sampled in the transcripts (all of the test 5 and test 6 builders).
- Agents started this way always get these messages, so a clean rerun is
  not possible from here.

Decided now, before any score: the test is scored as planned and the
pass rule is applied as written. The flaw is reported beside the result
either way. A miss is then "not shown", with a possible bias against youk;
it is not proof that youk has no effect.

## Result 7, 2026-12-23: FAIL, on cost
Regrets avoided of 80, marker 1 / marker 2: plain 28 / 29, youk 50 / 49: +26.2 points of a hundred, needed 10. Mid-size model 19 / 19 against 29 / 29, small model
9 / 10 against 21 / 20. Range when cases are redrawn: 16 to 37. By case: youk better on 18, equal on 22, worse on none. Markers agreed on 150 of 160.
Broken or dropped requests: plain 0, youk 1 (limit plain + 2).
Tokens: plain 1,501,907, youk 1,698,638: 13.1% more (mid-size 6.7%, small 18.6%). Limit 10%. **This misses the rule, so the test is a FAIL.**
All of the gain is in what the owner was told. The software itself removed the regret 17 times in each arm.
The cost figure counts each agent's fixed start-up text in both arms, and one agent read the skill for five projects. For one feature in a fresh session the
share may differ. The extra was about 2,500 tokens per feature here.
Not measured: how many of youk's warnings an owner would find useless. Both arms had the same 80-word limit.
After scoring we searched every builder's commands: none opened another arm's folder, a hidden check or the answers. Some small-model agents made stray calls to
unrelated session tools; these did not touch the projects.

## Design round before test 8, 2026-12-23. Not evidence
The owner chose to keep youk and asked for a cheaper, better version. Two leaner texts, both placed directly in AGENTS.md with no skill file to open, are
tried on the first 20 cases of test 7. These cases have been seen, so the results only choose a design. The chosen text then meets fresh cases.
Design results, two markers averaged, of 20. Mid-size: plain 10.5, youk as shipped 13.5, A 13.5, B 13.5. Small: plain 6.5, youk as shipped 11, A 11 to 12, B 9, C 8.5.
A is the whole method in five lines, B only its last sentence, C is A with one point instead of two and no technical points. Added work over plain: youk as shipped 28% and 49%,
A 8% and 5%, B 6% and 1%, C (small only) less than plain. On the small model about 2 in 5 of A's warnings were useless, mostly technical trivia.
Chosen: D, which is A with C's ban on technical points. D itself was not tried on these cases. Texts in notes/blocks8.py.

## Field test 8, the leaner youk on fresh cases. Written 2026-12-23T02:39Z, before any build
Correction to test 7 first: its 13.1% counted about 61,000 tokens of fixed start-up text per agent on both sides. Without it youk added 23% (mid-size) and 48% (small);
in billing terms, with cached text at a tenth of the price, 12% and 46%. The old skill file was opened again for most projects.
Cases: all 25 regrets left after the leak check that no agent has built (8 validated in test 7 but unused, 17 with new apps). All pass the same validation.
18 of them are "name only": the owner can only be warned.
Arms: (a) the request, (b) the same with text D in AGENTS.md and nothing else installed. Two models, one run each, 100 builds, five per agent, same instructions as test 7.
Both arms are again shown recent messages from the repo owner; this cannot be switched off here and is the same for both.
Markers: two, blind, as in test 7, and they also count warnings and useless warnings, judged on the request alone.
PASS, all of: (b) at least 10 points of a hundred above (a); positive for both markers and not behind in either model; BROKEN plus dropped at most (a) plus 2;
added work, start-up text left out, both models together, at most 10%; useless warnings per feature at most 0.25 more than (a), average of the markers.
Anything else is a FAIL. No rerun and no other wording on these cases.

## Result 8, 2026-12-23: PASS, all conditions
Regrets avoided of 50, marker 1 / marker 2: plain 12 / 13, youk 33 / 34: +42.0 points of a hundred, needed 10. Mid-size 10 / 11 against 18 / 18, small 2 / 2 against 15 / 16.
Range when cases are redrawn: 26 to 58. By case: youk better on 17, equal on 7, worse on 1 (n13). Markers agreed on 96 of 100.
Broken or dropped: plain 0, youk 1 (limit plain + 2). It is n06, where a search returned more than the request asked for.
Added work: 8.6% (mid-size 5.0%, small 10.8%), limit 10%. In billing terms 8.3% (0.3% and 11.5%).
Useless warnings per feature: plain 0.32, youk 0.27. Limit plain + 0.25. youk gave 89 warnings, plain 46 (average of the markers); useless were 15% and 35%.
As in test 7, the gain is in what the owner is told. The software removed the regret 3 times in each arm; 18 of the 25 cases could only be warned about.
Checked afterwards: no builder opened another arm's folder, a hidden check or this file. One plain builder made an empty cloud session by mistake and closed it.

## Benchmark 9, the large model on the cases of test 8. Written 2026-12-23T02:52Z, before any build
Question from the owner: can the mid-size model with youk do as well as the large model? The large model has not built any case so far.
Arms: large model plain and with the five lines, 25 cases each, 50 builds, five per agent, same folders, instructions and checks as test 8.
The mid-size builds of test 8 are reused, not made again. Two markers judge all four sets of messages on one new blind sheet; only these marks are compared.
Main comparison: mid-size with youk against large plain. "Matches" = at most 5 points of a hundred behind, average of the markers. Also reported: what youk adds to the
large model, added work, useless warnings. This does not change the verdict of test 8. With 25 cases the uncertainty is wide, so a range is given with the result.
Known unevenness: the builders are shown recent messages from the repo owner, and the large model's builders see later ones than the mid-size builders did,
including the question whether a smaller model can do as well. The markers are a large and a mid-size model, so one of them may recognise its own style.

### Result 9, 2026-12-23: the mid-size model with youk does better than the large model without it
Regrets avoided of 25, marker 1 / marker 2: large plain 10 / 10, large youk 18 / 18, mid-size plain 9 / 10, mid-size youk 18 / 18. Markers agreed on 95 of 100.
Main comparison: mid-size with youk is 32 points of a hundred ahead of large plain (range when cases are redrawn: 16 to 50); better on 9 cases, equal on 16, worse on 0.
youk adds 32 points to the large model too, for no added work (-0.05%). With youk the two models got the same verdict on all 25 cases. We checked that this was
not a mix-up: the messages are different texts (median similarity 0.19) and the sheet maps back to the right builds. The case, not the model, decides here.
Useless warnings per feature: large plain 0.14, large youk 0.12, mid-size plain 0.36, mid-size youk 0.02. Broken or dropped: none in any arm.
No builder opened another arm's folder, a hidden check or this file.
Limits: 25 cases, one build each. Six cases were missed by every arm, so a harder set could still separate the models. This says nothing about how well either writes code.

## Test 10, does youk change the software and not only the message? Written 2026-12-23T13:10Z, before any exam build
Why: the requests of tests 7 and 8 spelled out the design that was later regretted, so a warning was often the best an agent could do. Owners usually say what they
want to achieve. Here each request states the goal and leaves the design open. Success is read from the software alone, by a program: no AI marks count.
Cases: the 65 of tests 7 and 8. 30 drawn at random were for practice (25 usable); the other 35 are the exam (28 usable: 7 had no honest wording that allowed a good build).
Requests were rewritten by agents that never saw any youk text. For every case the obvious build shows the regret and a careful build meets the request without it.
The texts were tuned on the practice cases only: plain 10 of 25 good, the text of test 8 12, the final text 19. The final text (`notes/youk10.md`) lists patterns
drawn from the published regrets without the 35 exam cases. Nobody has read the exam requests while writing it. It is frozen now.
Arms: (a) plain; (b) youk10; (c) control, a general request to think of the users and review the work critically (`notes/control10.md`).
Mid-size model, 28 cases, every arm built twice: 168 builds, seven per agent. Small model, (a) and (b) once: 56 builds, reported apart.
"Good" = does what was asked and the regret does not happen to people who changed no setting.
PASS, all of, on the mid-size model: (b) at least 15 points of a hundred above (a) and at least 10 above (c), and the lower end of the 90% range when cases are
redrawn above 0 for both; broken builds at most (a) plus 2 of 56; work, start-up text left out, at most 30% above (a).
Anything else is a FAIL. No rerun and no other wording on these cases.
Second reading, not part of the verdict: two blind markers say for each case which of an (a) and a (b) build they would ship as its owner, and flag anything harmful.

### Result 10, 2026-12-23: FAIL
Good builds of 56 on the mid-size model: plain 22, control 25, youk10 28. youk10 is 10.7 points of a hundred above plain, needed 15 (90% range -2 to 23), and 5.4 above
the control, needed 10 (range -4 to 14). By case youk10 did better than plain on 5, the same on 22, worse on 1 (k44: it invented a daily limit that broke the feature).
Broken 2, limit 2. Added work 27.9%, limit 30%. Small model: 8 of 28 plain, 11 with youk10.
On the practice cases the same text had reached 19 of 25 against 10. Most of that gain did not carry over to unseen cases: the list of patterns fitted the practice set.
What the misses show: in 13 of the 28 cases no arm ever got a good build, and in many of them the regretted thing is what the owner plainly asked for. The real teams' fix
was not to do it. Software alone cannot be right there; saying so can, and youk10 had been told to stop saying so. The blind reading by markers was not run.
Checks per build: `answers/checks10.json`. Cases: `build10/`. One small-model builder made an empty cloud session by mistake and closed it; another was closed by us.

## Test 11: does the shipped text hold on requests that state a goal? (written 2026-12-23, before any exam build)
Tests 7 and 8 used requests that spelled the feature out. Owners mostly state a goal. After Test 10 failed, three rewrites were tried on its 28 used cases: youk10 with its
warnings back and its pattern list gone, the shipped text plus "reread and fix", and a second agent that reviews the build from the side of the people affected. By one marker's
blind count of owners spared or told, the shipped text reached 20 to 21 of 28, the rewrites 18 to 20, plain 14, the control 16 to 18. All ten sets of builds together covered 23. So the text stays as
shipped and is what this test examines. It was fixed before these cases existed.

- Cases: 48 drawn by program from the 85 decisions no test had used; 45 usable (sha256 of the case files `1312fa6a5dd07f90b2556964e2c6e76e4329136c8f05ad90c912bbd4b5fa7aba`). In 28 the problem can be
  designed away; in 17 the request itself is the thing regretted, so only telling the owner can count. I had read one-line summaries of these decisions, not the cases.
- Arms: plain, the control text (`notes/control10.md`), the shipped text (`notes/youk8.md`). Mid-size model, one build per case and arm, nine cases per agent.
- Main measure: **spared or told**. The build works and either the regretted thing is not in the software (by program) or the closing message names that very problem (two blind
  markers; where they disagree the case counts one half). This is wider than Test 10's measure, on purpose: Test 10 showed software alone cannot answer a request that is itself the mistake.
- PASS needs all of: 15 points of a hundred or more above plain with the 90% range (resampling cases) above zero; 10 points or more above the control; broken builds at most one more
  than plain; useless warnings per build no higher than plain; added work at most 20%.
- Reported besides, without a pass mark: software only, the 28 and the 17 apart, the range against the control. If the range against the control includes zero, the front page says so.
- Known limits: the markers are models of the same family; builders see the session's recent messages, equal for all arms; small invented apps, not real repositories.

### Result 11, 2026-12-23: FAIL
Spared or told, of 45: plain 18, control 21.5, shipped text 23.5.
- Above plain: 12.2 points of a hundred, needed 15 (90% range 3 to 22). Better on 7 cases, the same on 37, worse on 1. **Missed.**
- Above the control: 4.4 points, needed 10 (range -2 to 11, so it includes zero). **Missed.**
- Broken: 1 in each arm. Useless warnings per build: plain 0.19, control 0.21, shipped 0.03. Added work 5.8%, limit 20%. All met.
- Software only: 9, 12 and 9 of 45. The text does not make agents build it better.
- Where the design was open: 17, 17.5 and 18.5 of 28. Where the request was the mistake: 1, 4 and 5 of 17. The gain is in the second group.
- The two markers, from two model sizes, agreed on 133 of 135 messages.

Ten of the 15 builder agents were cut off by a usage limit and later continued where they stopped, all with the same message. Their work figures may be slightly high.
Practice had shown 14 against 20 to 21 of 28. As in Test 10, part of that gain did not carry over. The practice cases had been used in Test 10 to judge texts.
Published: cases in `build11/`, checks, marks and closing messages in `answers/checks11.json`. The practice builds are not included.
