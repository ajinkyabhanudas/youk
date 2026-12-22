# Reviving youk: product, engineering and launch plan

2026-12-22. Written after the tests in `next/eval`, so each claim points at a result or says it is a guess.

## The bet

Models already hold general wisdom. They do not hold what you learned from your customers, field and past mistakes, and today that stays locked
in one repository. youk carries it to the next project and checks whether it was true.

**For:** people who build several products, or several products for clients: solo founders, small agencies, consultants, staff engineers who move between teams.
**Not for:** one long-lived codebase. The built-in memory of the agent is enough there.
**Job:** "When I start a feature, stop my agent from repeating a mistake I already paid for somewhere else."

## What we learned, and what it changed

| Finding | Evidence | Change |
|---|---|---|
| A longer planning method does not beat one plain sentence | 6 cases, 2 markers | method cut |
| A lesson the model already knows changes nothing | 0 of 3 | only surprises are offered; the agent is told to skip the rest |
| A lesson it cannot know changes the build | 7 of 8 with, 0 of 14 without | this is the product |
| Agents save truisms if allowed | 13 saved in 3 runs | held calls no longer become lessons |
| An old lesson can clash with a new request | 1 of 8 refused it | the request wins, the clash is shown first |
| Lessons can be drafted from git history | 4 found in this repository, each with a quote | answer to the empty start |

## Where we stand

The space is crowded. Several tools keep memory; some are very popular. In the docs we read, none checks a lesson against git later, and
moving lessons between projects is off by default, a paid or shared pack, or missing. That gap is narrow and could be copied in weeks. What is hard to copy is a
public record of honest results and a user's own scored lessons.

We will not compete on: recording everything, search, dashboards, team sync, planning documents.

## Rules we hold ourselves to

1. No claim without a test in the repository that others can rerun. Failed tests are published next to the good ones.
2. No telemetry. We learn from people who choose to tell us.
3. Nothing is taught, sent or installed without a yes. `forget` and `init --remove` always work.
4. The request in front of the agent outranks the memory.
5. Every feature must remove a named failure. If the score shows it does not help, it goes.
6. The whole tool stays small enough to read in one sitting.

## Plan, with gates

Each stage starts only when the one before passes. The numbers are our choices, not benchmarks.

**1. One person, real work (2 weeks).** The owner drafts lessons from two past projects, then builds three real features.
*Pass:* at least one lesson changes a build in a way the owner agrees with. *Stop:* none does, and the owner would not miss it.

**2. Five outside builders (4 weeks).** People with two or more products. Watch the first install without helping.
*Pass:* 4 of 5 get a true lesson from their own history in ten minutes; 3 of 5 still use it in week four; each can name one thing it caught.
*Stop:* fewer than 2 still use it. Then the idea is wrong, not the marketing.

**3. Public launch.** Lead with the failed run and the payroll trial. Places, in order: plugin directories, a Show HN, a written account of the
experiment. Have the maintainer free for two days to answer.
*Pass:* 10 people we do not know report a caught mistake within 30 days. Stars are not a goal.

**4. Make it the only youk.** Move `next/` to the root, archive the old servers with a note on how to keep using them.
*Pass:* stage 2 passed and nobody relies on the old servers, or has a way across.

## What to measure

| Question | Number | Where |
|---|---|---|
| Does it matter? | features where a lesson changed the build, by the user's word | issue template, interviews |
| Is it right? | held and returned against reworked | `youk.py score` |
| Do people get started? | minutes to the first true lesson | watched installs |
| Does it stay? | still used in week four | asking |
| Is it cheap? | extra tokens per feature, now about 21,000 | `next/eval/trial` |

## Biggest risks

| Risk | What we do |
|---|---|
| Real lessons rarely apply | stage 1 tests it before anyone else is asked |
| A wrong lesson spreads to every project | user approves, git scores, two reworks and it is dropped |
| Agent makers add this to built-in memory | stay a plain file anyone can take away; be the honest scorekeeper |
| Git is a weak judge | say so; "held" is not called "good" |
| Private client details leak into a lesson | wording shown first, only the general form is shared |
| Token cost | next work item: shorten the list without losing the match |

## Next work, in order

1. Stage 1 with the owner. Nothing below matters more.
2. Repeat the trial with a different app, and lessons taken from real history, not written for the test.
3. Cut the token cost.
4. Try it in a second agent product, not only a second model.

## Decisions only the owner can make

- Start stage 1: which two projects.
- Whether the old servers are archived at stage 4.
- When, where and under which name to post. Nothing has been posted.

## Launch text, draft for stage 3

> **Show HN: youk, your agent already knows best practice, so only teach it what surprised you**
>
> I kept paying for the same mistakes in different products, because my agent forgets everything between repositories. youk is one skill
> and one Python file. It carries lessons between projects, and git later says whether each piece of advice survived.
>
> The first version did nothing. Agents found the right lesson and then built what they would have built anyway, because the lesson was
> common sense. So now it keeps only what a good agent would get wrong without you. In a small trial, 7 of 8 agents with such a lesson built the
> right thing, and 0 of 14 without it. One app and one lesson, so please try to break it: the code, prompts' results and failed runs are in the repo.
>
> [Before posting: add what happened in stages 1 and 2, and keep the first sentence only if it is true for whoever posts it.]
