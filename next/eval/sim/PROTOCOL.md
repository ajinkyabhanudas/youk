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
