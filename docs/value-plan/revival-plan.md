# Reviving youk: where it stands and what comes next

2026-12-23, after the eighth field test. Evidence: [`next/eval/field`](../../next/eval/field/README.md).

## Verdict

**youk passed.** On fresh cases, working software and two model sizes, five lines in `AGENTS.md` raised the share of regrets avoided or warned about from 25%
to 67%, for 8.6% more work and no extra noise. Every condition was written down first.

How it got here: test 7 showed the benefit but broke its cost limit, which under the rule meant archiving. The owner chose to keep youk and make it cheaper.
The cost turned out to be a skill file that agents kept reopening, so the method now sits in the project's own instructions.

**It is ready for its owner to try. It is not ready for a public launch**, because no real builder has yet said the warnings are worth reading.

## What the evidence says about each idea

| Idea | Result | Decision |
|---|---|---|
| Lessons carried between projects | 0 of 40 outcomes changed; a matching lesson existed in 5 | no longer the pitch; optional and off |
| A better planning method | no gain over one sentence, in made-up and real cases | dropped |
| Plan, build, prove with tests | 32 of 40 against 31 | dropped |
| Product manager questions, when asked for advice | +2 points of a hundred | not needed; agents do this when asked |
| Product view when nobody asks, described builds | +9 and +8 points, marks were 10 and 15 | missed |
| Product view when nobody asks, working software | +26 points, mark was 10; 13% more tokens, limit was 10% | benefit shown, cost missed |
| The same view in five lines, no file to open | +42 points on fresh cases, 8.6% more work, fewer useless warnings | **passed; this is youk now** |

## The product view

A developer asks "is it built right?". The owner also needs "should it be built like this, for whom, and what will it cost us?". Agents can answer
that, but mostly do so only when asked. The skill now asks for them, before each feature:

- **Customer value:** who gains, and what do they do today without it?
- **People who never asked:** what do they get by default?
- **Growth and retention:** where do customers differ so much that one rule drives some away? Would something smaller do?

Not tested: whether this view helps growth. Git history shows what teams took back, not what customers paid for or left over.

## Next steps

1. **The owner, two weeks.** Put the five lines in one real project. After each feature, note one word per warning: useful, known or useless.
   *Go on* if at least half were useful. *Stop* if most were useless: then the marking models were wrong about people.
2. **Nine outside builders, in three groups.** Only after step 1. Groups and limits: [`fit.md`](fit.md).
3. **Public launch.** Lead with the test and the seven failures before it. The five lines are the pitch: nothing to install, works with any agent.

## What makes it different

Many tools in this market offer memory, planning steps or long rule files. We have not tested theirs, so we do not claim to beat them. youk is five lines,
tested as they ship against decisions real teams took back. The lines are easy to copy. The test set is not: 65 working cases with
hidden checks, which can judge any such tool, including a rival's.

## Who it would be for

People who build without a product manager beside them: solo founders, small agencies, engineers who own a feature alone. Teams with a product
manager already have someone who asks.

## Rivals

Memory tools keep records of past sessions and some are very popular; youk does not compete there. Built-in agent memory covers the one-codebase case.
If agent makers have their agents offer this view unasked, youk has no job left.

## Rules

1. No claim without a test in the repository. Failures are published next to passes, with the pass mark written first.
2. The owner and other people are asked to use it only after it has passed.
3. No telemetry. Nothing is taught, sent or installed without a yes.
4. The request outranks youk's opinion: it builds what was asked and says what it doubts.

## The owner decides

- Which project to try it in, and when it goes to outside builders.
- What happens to the old servers. They have not been touched.
