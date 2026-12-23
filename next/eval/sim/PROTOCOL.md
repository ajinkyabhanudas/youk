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

**PASS, all three:** (1) D in **three** is at most half of D in **fix**, and at least 2 of 20 judgments fewer; (2) wants met in **three** at least as many as in **ask**; (3) tokens the agent side
spends in **three** are no more than in **fix**.

**Limits.** A model playing an owner is not an owner. It is more patient, more literal, and shares the builder's blind spots. A pass here means "good enough to be worth a real person's time", not proof.
