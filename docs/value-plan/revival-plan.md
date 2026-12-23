# Reviving youk: where it stands and what would justify going on

2026-12-23, after the seventh and last field test. Evidence:
[`next/eval/field`](../../next/eval/field/README.md).

## Verdict

**Under the rule set beforehand, youk is archived.** The last test asked for at least 10 points of benefit and at most 10% more tokens. youk gave 26
points and cost 13% more. The rule needs both, so this is a fail, and the limit is not moved after the fact.

Nothing has been archived yet. The benefit was much larger than expected, so the owner decides: apply the rule, or knowingly accept the cost.
Accepting it would be an exception, not a pass.

## What the evidence says about each idea

| Idea | Result | Decision |
|---|---|---|
| Lessons carried between projects | 0 of 40 outcomes changed; a matching lesson existed in 5 | no longer the pitch; optional and off |
| A better planning method | no gain over one sentence, in made-up and real cases | dropped |
| Plan, build, prove with tests | 32 of 40 against 31 | dropped |
| Product manager questions, when asked for advice | +2 points of a hundred | not needed; agents do this when asked |
| Product view when nobody asks, described builds | +9 and +8 points, marks were 10 and 15 | missed |
| Product view when nobody asks, working software | +26 points, mark was 10; 13% more tokens, limit was 10% | benefit shown, cost missed; owner decides |

## The product view

A developer asks "is it built right?". The owner also needs "should it be built like this, for whom, and what will it cost us?". Agents can answer
that, but mostly do so only when asked. The skill now asks for them, before each feature:

- **Customer value:** who gains, and what do they do today without it?
- **People who never asked:** what do they get by default?
- **Growth and retention:** where do customers differ so much that one rule drives some away? Would something smaller do?

Not tested: whether this view helps growth. Git history shows what teams took back, not what customers paid for or left over.

## The last test, as set beforehand

On running software rather than descriptions, with fresh cases and the skill as it is now:

1. At least 40 real product regrets, built as small working apps, hidden checks, two model sizes.
2. *Pass:* the regret is removed or named at least 10 points of a hundred more often than with no skill, with no request dropped, and at most
   a tenth more tokens.
3. *Stop:* anything less. Then archive youk and publish the results as the useful part.

Known weaknesses: both sides had been shown a message about customer value, which may have lifted the plain side; the whole gain is in warnings, not in the
software; useless warnings were not counted; models did the marking.

If the owner keeps youk, the open question is whether real builders find the warnings worth reading. The next step would be the owner and then five outside
builders, before any public launch.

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

- Whether to archive youk under the rule, or keep it as an experiment that costs about 2,500 more tokens per feature.
- What happens to the old servers. They have not been touched.
