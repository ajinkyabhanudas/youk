# Test 14: simulated owners use it in a real browser (written before any case existed)

**Question.** With the same number of contacts with the owner, does letting them click through three directions first get closer to what they had in mind than the usual ways of working?

**Owners.** Each case is a request an owner would really type, plus a private brief the builder never sees: what they picture, four things that would make them say "yes, that", two that would
make them stop the work, and how they talk. Cases are written by an agent that is told nothing about the tool being tested. A low-cost model plays the owner from the brief and uses every page in
Chromium through `play.js`, by clicking and typing.

**Three ways of working, two contacts each**

| | contact 1 | contact 2 |
|---|---|---|
| **fix** | uses a first working build, says what they think | uses the corrected build |
| **ask** | answers up to five questions | uses the build |
| **three** | clicks through `next/three-ways`, sends the answer the page wrote | uses the build |

Same low-cost model, same instructions and size limit for every build. Owners answer what they are asked, truthfully and in character, and do not volunteer the brief.

**Marking.** At contact 2 two separate judges play each owner and use the three builds in shuffled order without knowing how each was made. For each: **D** (this owner would change the
direction), **S** (small corrections) or **C** (carry on); how many of the four wants are met; how many of the two stops are hit. Averages over the two judges.

**Practice** on 4 cases, as many rounds as needed; everything may change. **Exam** on 10 new cases that nobody looks at until the skill is frozen; run once per version, never on the same cases twice.

**Changed before any build existed: the owner raised the bar.** What is built must move a business number, or it is a failure, however much the owner likes it. So the old pass mark is replaced:

- Every case gets records (six past weeks with what was done and what came of it, and this week's open items), a list of things staff can do with the minutes each takes, and a weekly limit of
  minutes. Every builder gets these. A hidden file holds what each action on each open item would really earn, made by a rule that the past weeks show and the request does not mention.
- **The week.** A low-cost model plays the worker. It sees only the finished product in the browser, at most 20 steps, and writes down what it would do this week. `world.py` checks the minutes and adds up
  the result. No model scores this. **Lift** = (result - today's habit) / (best possible - today's habit).
- **Success for a case** = the owner would not change direction (neither judge says D) **and** lift is at least 40%. Everything else is a failure.

**PASS, both:** **three** succeeds in at least 8 of 10 exam cases, and in at least 2 more than each of **fix** and **ask**. Agent tokens are reported for all.

**Limits.** A model playing an owner or a worker is not one. It is more patient, more literal, and shares the builder's blind spots. The records are invented and cleaner than real ones. A pass means
"likely to move the number in a business like these", not that it moved one.

## Practice findings and one change (before any exam case was opened)

Four practice cases, two blind judges and one worker on 16 builds:

| version | judged D / S / C (of 8) | wants met (of 4) | lift, four cases |
|---|---|---|---|
| first build from the request and the records | 8 / 0 / 0 | 0.4 | 1.00, 0.98, 1.00, 1.00 |
| corrected from the owner's reaction (**fix**) | 2 / 5 / 1 | 2.8 | 0.40, 0.00, 0.14, -0.34 |
| **three** directions, then the pick | 5 / 3 / 0 | 1.9 | 1.00, 0.98, 1.00, -0.13 |
| rehearsed by a fresh agent, no owner contact | 8 / 0 / 0 | 1.9 | -0.12, 0.26, 0.14, -0.30 |

What earned was in a build nobody would use, and correcting it to please the owner took out what earned. Owners said nearly the same after one plain build as after three directions, so three directions
bring out nothing extra. **three** is dropped. The exam arm is **both** (`next/both/`): find what earns, build the thing they would use with that inside it, have a fresh agent rehearse it and check by script that it
still earns, before each of the same two owner contacts. The pass mark is unchanged, with **both** in place of **three**.

**both** uses more agent runs than **fix**. That is reported, not part of the pass mark.

**Practice round 3, `both` against `fix` on the same four cases** (one judge in at the time of freezing): **both** D/S/C 0/3/1, wants 3.0, stops 0.0, lift 0.74, 0.98, 1.00, 0.30; **fix** 1/3/0, 2.75, 0.25, lift 0.40, 0.00, 0.14, 0.27.
The skill is frozen at the commit that adds this line. The exam's **fix** and **ask** arms were started before the freeze; they do not use the skill. No exam case has been read by whoever writes the skill.

**Exam 1 result: not passed.** Ten sealed businesses, 30 builds shuffled, two blind judges, one blind worker per build.

| | success (needs both) | judges D / S / C | wants met of 4 | lift, average | tokens per case |
|---|---|---|---|---|---|
| **both** | 6 of 10 (needed 8) | 0 / 16 / 4 | 2.95 | 0.40 | about 190k |
| **ask** | 5 of 10 (needed to be at most 4) | 3 / 17 / 0 | 2.45 | 0.37 | about 38k |
| **fix** | 0 of 10 | 0 / 9 / 11 | 3.15 | -0.08 | about 57k |

What it showed:
- The usual way (build, hear the owner, correct) made the best liked builds and earned nothing in ten out of ten. That gap is real.
- **both** no longer loses the money between the script and the screen: its builds earn about what its script's plan earns. The script was the ceiling: its own plans reached 0.32 on average on these cases, against 0.99 in practice. It bet on one pair of fields and refused most of the rest.
- Slips: one builder printed the plans of cases it was not building (same arm). One rehearser deleted saved browser visits of another, who was told to reopen them. Token counts include about 70k of starting context for each agent, and judges, owners and workers are left out.

**Change after exam 1** (these ten cases are now practice). `payoff.py` weighs every split of the records by one or two fields instead of picking one. On 59 invented businesses from a separate generator, seen by neither version, the average lift of its plan is 0.64 against 0.14 for the old one, 80% clear the 0.4 line against 34%, and 5% end below today's habit against 39%. An input for the developer's own hunch about which fields matter was tried, added 0.02, and was dropped.
The skill also says less on screen, follows the owner's reply to the letter, and rehearses only the week the second time.

**Exam 2, written before its cases exist.** Ten new sealed businesses, by agents that have not seen the skill, and harder: the hidden rule may rest on one, two or three facts, about 1 in 20 values is missing, and habit steers what was tried more. Same three arms, same judges' and workers' instructions, same pass mark: **both** succeeds in at least 8 of 10 (no judge says D, and lift at least 0.4) and in at least 2 more cases than each of **fix** and **ask**. The skill and script are frozen at the commit that adds this paragraph. Run once.
A known limit: the invented worlds follow a rule with noise, and the script looks for that sort of rule. Real records can be thinner, or steered by reasons nobody wrote down.

**Exam 2 result: not passed.** The pass mark was 8 of 10 for **both**, and 2 more than each other arm.

| arm | succeeds | judges' marks (of 20) | wants met (of 4) | average lift | agent tokens per case |
|---|---|---|---|---|---|
| both | 5/10 | 2 D, 15 S, 3 C | 2.85 | 0.26 | about 156k |
| ask | 1/10 | 11 D, 9 S, 0 C | 1.80 | 0.10 | about 37k |
| fix | 0/10 | 0 D, 9 S, 11 C | 3.20 | 0.05 | about 50k |

The tokens leave out the owners, judges and workers. Lift by case for **both**: -0.26, 0.85, 0.22, 0.68, -0.55, 0.05, 0.40, 0.62, 0.12, 0.43.
What went wrong:
- **The script's own plans were the ceiling again** (0.14, 0.85, 0.00, 0.68, -0.55, 0.12, 0.35, 0.83, 0.38, 0.44). With each action working for its own reason, about 170 untidy rows are often too few on the first day. One plain bug too: a single missing value stopped it seeing that results go in proportion to an amount.
- **The builds that owners liked best earned nothing, again** (**fix**), and the ones that earned were liked less: owners asked why these ones, what to say, and for bigger, fewer things.
Instinct did not rescue it: guesses about when each action works, written by an agent before seeing any results, scored 0.31 on these ten by themselves, and mixing them in helped here and hurt on the older cases. Left out.

**Change after exam 2** (its ten cases are now practice). The earning part is no longer advice that the building agent words by itself. It is a script, `payoff.js`, pasted into the build, which marks this week's few items inside the thing the owner already likes and learns again from every result. The skill now builds the liked thing first and puts the part in last.
Practice on those ten: put into the corrected builds that owners liked, a worker did the script's week exactly in 9 of 10. In a first version two of ten were rejected, both where the builder had put a list of advice on top; with "marks in place, never a list" none of the five redone was. Over eight weeks of learning (each world extended by seven weeks from its own generator) lift is at least 0.4 in 8 of 10, against 4 of 10 on the first day; two stay under it (0.05 and 0.18), none under today's habit. Starting with no records at all, 2 of 10 reach 0.4 in eight weeks, and one ends under the habit.
Tried and left out because they added 0.01 or less on 80 to 120 invented businesses: other settings of the script, and two reasons per action.

**Exam 3, written before anyone but its writers has opened its cases.** Ten new sealed businesses in ten trades not used before, made by agents that have not seen the skill, as hard as exam 2, each with seven later weeks that stay private. Two arms: **both** (the skill: build, the owner reacts, change it and put the part in, a fresh agent checks) and **fix** (build, the owner reacts, change it). **ask** lost both exams and is dropped. Two blind judges, one blind worker.
**What changes in the measure, and why:** lift is now taken over eight weeks, not one, because the claim is now that the build learns, and a business number is not a one-week thing. Week 1 is what the worker did from the build. From week 2, **both** follows its script on everything that has happened so far, with as many of its choices dropped at random as the worker missed in week 1; **fix** does not learn and keeps its week 1 lift. The first-week lift is reported beside it. The worker may take up to 45 steps per product instead of 20: with one item on screen at a time, 20 could not finish a week.
**Pass mark, unchanged:** **both** succeeds in at least 8 of 10 (no judge says D, lift at least 0.4) and in at least 2 more than **fix**. Also reported, without a pass mark: the same businesses started with no records.
Known before the start: one world writer's script printed totals (no rules) of four of the other writer's cases, and it calls case 02 thin, with few successes a week. The skill and script are frozen at the commit that adds this paragraph. Run once.

**Exam 3 result: not passed, and worse than the plain way.**

| arm | succeeds | judges' marks (of 20) | wants met (of 4) | average lift, eight weeks | first week | agent tokens per case |
|---|---|---|---|---|---|---|
| both | 1/10 | 2 D, 16 S, 2 C | 2.15 | 0.19 | 0.22 | about 116k |
| fix | 3/10 | 0 D, 17 S, 3 C | 2.60 | 0.32 | 0.32 | about 63k |

The tokens leave out the owners, judges and workers. Lift by case, **both**: 0.05, 0.39, 0.01, -0.36, 0.38, 0.20, 0.22, 0.18, 0.38, 0.44. **fix**: -0.23, 0.33, 0.16, 0.05, 0.35, 0.63, 0.15, 0.84, 0.36, 0.60. Started with no records, the script reaches 0.4 in 1 of 10.
Departures: the agents that fixed trust notes were also told to leave out an action that the records plainly say is impossible, which the skill does not say; two plain builders shared a scratch folder and one rebuilt its pages; one owner read a text box with its own script.

**Why.** What earns in these ten is trade knowledge (light hives need feeding; old questions need parish records), resting on two or three facts for each action. About 170 noisy rows do not show it. Even with about 1,000 rows and every "what if" filled in, the script averages 0.52 on the first week. The plain builds carry some of that knowledge already, from the model, and the script put weaker guesses in its place.
**What three exams say together.** The skill went 6, 5, 1 of 10. After each exam it was changed until the old cases looked good (8 of 10 before this one), and that did not carry over to new ones. So practice results here predict little, and more rounds on invented businesses would not settle whether it moves a real number. The skill is not listed in the plugin and should not be.
**What did hold in all three:** showing a working version, letting the owner react, and correcting it. None of the 60 judges' marks on **fix** was a rejection, against 14 of 40 for asking questions first. It makes things people accept. It does not reliably make them earn (0, 0 and 3 of 10).
