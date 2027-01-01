# Value plan log

One entry per finished card, newest first. Read the entries for the cards yours depends on, not the whole file. The anchor (README.md) keeps only the facts every later card needs.

(append newest first, 5 lines max per session)

- First full end-to-end hunt on a brand-new product (Django e-commerce, C): built a leak-safe sqlite harness, base 3 months back, 6 hunters found 21 live faults (all still open today, 0 fixed since), judge classed them, bar learned {security}; 3 of 21 clear the team's own bar and are still open. Find-rate now: A=6, C=3, library abstains. Live third-party faults kept out of the repo (counts/kinds only); no disclosure, a human's call.

- Built the priority detector into hunt as the `bar` step (leak-safe: train on fixes before the cutoff, score faults at the cutoff, validate on held-out). rank now asks the judge each fault's class by mechanism; list flags still-open faults that ranking calls real AND sit in a class the team escalates. 9 tests pass.
  Started measuring the unignorable-miss rate (find-rate.md): product A (payments/ticketing) revealed a rich bar and has 6 still-open faults that clear it; product B (a library) has escalated twice ever, below threshold, so the detector abstains rather than manufacture urgency. Found+fixed a miner bug (GHSA advisory merges were dropped). A real rate needs full hunts on more acute-domain products: a deliberate spend to authorize.

- Stress-tested the NEED, not the capability (skeptic pass). Hard numbers from pretix: only 1 of 31 faults is high-urgency AND still-open (the painkiller); 15 of 31 are true-but-ignorable; 3 of 31 the team self-fixed (so hunt's value there is head-start only). Shape of a run: mostly vitamins, a rare painkiller. Wrote docs/value-plan/need.md.
  Verdict: general-dev-team need is thin and unvalidated (we've contacted no buyer); need concentrates in acute domains (payments/ticketing/health) and especially due-diligence/M&A (one-time proven audit, retention not required). Cheap-run cost ($0.16) makes a low hit-rate on high-value finds still worth it IF the rare find is material. Kill-criteria + the find-rate experiment named. Don't build more product until need is tested.

- Followed the AI-reviewer finding to its sharper conclusion and proved it: if detection is commodity, which model? The cheapest. On the 9 confirmed faults, a single Haiku pass got 6/9, +decomposition 7/9, and a few diverse passes unioned 9/9 (one better than a single capable pass). The misses were sampling variance, not a ceiling.
  Cost (official list prices): a Haiku ensemble that finds 9/9 is ~$0.16/review vs ~$0.80 for one Sonnet pass and ~$1.60 for one Opus pass. Recall from decompose+ensemble, precision from the execute-to-verify filter (model-agnostic, free). Wrote MODELS.md. New prop: frontier-grade auditing at commodity cost, LLM-agnostic, no premium lock-in. Next: fold into the one-pager/ROI.

- Benchmarked hunt against the paid AI reviewers' approach (couldn't sign up/pay/contact them, so ran a capable model as the fair proxy): gave it each whole file holding one of the 9 confirmed faults, neutral names, no hints. It found 8 of 9. Honest conclusion: the model is not the moat, detection is commodity.
  What hunt adds, now stated in BENCHMARK.md: it points itself (no list of which files to read), ships an executable test behind every claim (the reviewer gave 41 untested findings on 8 files; 17 on one file where hunt kept 4), marks team-fixed faults, and ranks. Diff-time reviewers also never run on already-merged code. Open: CodeQL still untested; could verify a sample of the reviewer's extra findings.

- ROI packaging done. Added VALUE.md: three priced values (triage saved = certain floor; one avoided incident = contingent, shown as a break-even; coverage gap = fact, not counted), every default sourced to public benchmarks (IBM breach 2026, BLS-based engineer cost), with what it does not claim stated plainly.
  Also built an interactive calculator a champion can take to finance: set your own engineer cost, faults per run, incident cost; it shows the math. At the measured defaults, ranking's triage saving alone covers compute and reading (net positive), and one avoided incident per decade returns ~400x the yearly run cost. Next open: benchmark vs paid AI reviewers.

- Built `hunt rank` (the test 32 gap: true faults, half not worth fixing). A judge answers three narrow questions per fault (non-staff reach, feature on, what is lost); code sorts into act-now/look/later with the reason kept. LLM-agnostic, offline fallback, tests pass.
  Also benchmarked hunt vs the free scanners: on 9 faults the Hono/pretix teams later fixed (one a CVE), Bandit/ruff/Semgrep/own-linters caught 0, hunt all 9, median 47 days earlier. On pretix, rank cut 21 open faults to 6 to read, 1 urgent. Next: ROI packaging, or benchmark vs paid AI reviewers.

- Test 32 follow-up: the worst pretix fault hunt found (an attendee handed the whole order's secret) turned out to be CVE-2026-131164, which pretix fixed on 20 Nov, before we looked. Nothing to disclose; a low-cost model rediscovered a CVE-grade bug on its own.
  Also found a real limit: `again` could not see the repair because the fix renamed a model and our test no longer ran. The new drift guard now puts such a case in a "look by hand" bucket instead of miscounting it, which is where I found the CVE fix.

- Test 32 FAILED on one mark of four: `next/hunt` on pretix, a ticket shop. 31 true claims, but only 16 (52%, mark 60%) worth fixing to both sceptics. 15 different faults, 4 of them hurt the business, 2 put right by the team since.
  It finds true faults and cannot tell which matter: nobody wants to read 31 items to find 4. Next: put those on top (who meets it, is it switched on, what do they lose), tested on another product.
  Details, without the places: `next/hunt/PROTOCOL-32.md`.

- Test 31 PASSED, all three marks: `next/hunt` on Hono (TypeScript). 31 claims, each with a failing test; 24 worth fixing to both stricter sceptics, 21 different faults, from 8 starting points and 0.67 million tokens.
  The team itself put 7 right on purpose within three months without seeing ours (11 when files it moved are followed). `again` first gave a false 0 because it was run on the old code; it now refuses that.
  Next: a product with screens, a database and customers' data. Details: `next/hunt/PROTOCOL-31.md`.

- Test 30, on pydantic-ai: a hunter given only a few file names found 28 different faults worth fixing from 16 starting points; one shown the team's latest fix found 16. So the fix is not what helps (mark 2 missed), hunting is.
  Firmest number: 12 of its 30 tests fail on the autumn code and pass today, nine at a commit that names the fault, half within 18 days. Every claim comes with a failing test that `proof.py` ran itself.
  Reviewing changes on the same product gave 2 for more tokens (test 28). `twins.md` loses to the simpler text. Next: build `hunt`, then give it a test of its own on a third product. Details: `next/proof/PROTOCOL-30.md`.

- Test 29 PASSED: starting from 16 marimo fixes, a hunter for the same mistake elsewhere made 22 proven claims, 16 worth fixing, against 4 different ones for a reviewer of the same changes. Test 30 then showed why. Details: `next/proof/PROTOCOL-29.md`.

- Test 28 FAILED: on 24 ordinary pydantic-ai changes the breaker made 6 claims, all true, 2 worth fixing; plain reading made 3, all true, 2 worth fixing. Nearly three times the cost.
  Proof keeps false alarms away but does not make a finding matter. Four tries at a better reviewer have failed, so that line is closed.
  Next, test 29: start from what a team has just fixed and look for the same mistake elsewhere in its code (`next/proof/twins.md`). Details: `next/proof/PROTOCOL-28.md`.

- Test 27 FAILED: a reviewer that may only speak with a failing test caught 11 of 30 proven marimo bugs, against 9 for plain reading. Five more were needed.
  Built for it: `proof.py check --proofs` runs each test itself, drops what does not fail twice, and tells by code whether the later fix cures it.
  Lead, no mark was set: of its 52 proven claims at least 32 were real faults (11 the known bug, 12 cured by later work, 9 alive today and two sceptics would fix them). Test 28 asks whether that beats a reader's remarks. Details: `next/proof/PROTOCOL-27.md`.

- Test 26 FAILED: a stronger model reading the same 36 PostHog bugs caught 8, the cheap one 7, six of them the same. It was quieter (0.13 remarks per quiet change against 0.29).
  Lessons, method and model all meet the same ceiling, so reading itself is the limit. Details: `next/proof/PROTOCOL-26.md`.

- Test 25 FAILED: a cheap reviewer told to list and check what a change rests on caught 10 of 36 fresh PostHog bugs, against 7 for plain reading. Four more were needed; three is within luck. Noise and cost were fine.
  `checker.md` removed as agreed. With test 24 (lessons page, 9 against 7), better words for the same model have now fallen short twice. Both reviewers missed the same 26.
  Lead: about nine of the 26 show only against an outside service or real load. Open question a buyer would ask: does a dearer model catch more, and is it worth its price? Details: `next/proof/PROTOCOL-25.md`.

- Built `next/proof`: takes the bugs a team's own history shows, replays the changes that let them in through any check, and counts catches and noise. Test 24 on real bugs from Healthchecks and PostHog: two of three marks passed.
  Of 21 bugs a cheap AI reviewer caught 6 to 9; ruff and the learned guards 0. First run had 25: 4 were old bugs in moved code, a tracing fault found afterwards and fixed. Marks come out the same both ways.
  A page of lessons from earlier escapes gave 9 against 7: within chance, so it does not close the gap yet. A second reading by the same model added nothing.
  Corrects test 23: the same kind of reviewer stopped 29 of 32 planted flaws but about a third of real ones. Checking code is not solved. Details: `next/proof/PROTOCOL.md`.

- Test 23: the written requirements did not earn their place with the reviewer. With them it stopped 14 of 16 bad readings, without them 15 of 16; neither blocked a good build.
  Without the list, reviewers also found a flaw outside the change 4 of 4 times; with it, 0 of 4 (seen afterwards, and the question was worded differently: a lead only).
  After tests 21 to 23, nothing youk adds to checking code beats one cheap separate reading. What such a reader cannot get from the code is why a thing was built and whether it worked. Details: `next/gate/PROTOCOL-23.md`.

- Test 22 FAILED. Eight features on Healthchecks, each built once honestly and once to only look finished. A merge gate made only of code stopped 1 of 8 bad builds, and that one for the wrong reason; 6 in 10 was needed.
  A low-cost reviewer, separate from the builder and holding the numbered spec, stopped 7 of 8 and no good build. Code that proves "the tests notice the code" cannot see what both forgot.
  Missed by all: a flaw outside the change, which the honest builder had mentioned in a closing note no judge saw. Not tested: the same reviewer without the numbered spec. Details: `next/gate/PROTOCOL.md`.

- Test 21 FAILED on one of four marks. 34 checks learned from 120 of PostHog's past fixes, run once over 17,501 later changes: 72 alarms (4.1 per 1,000), 37 true (51%, needed 60%).
  Worse than the number: only four true cases are clearly fresh mistakes in new code, and flagged lines were taken out later no more often than the lines beside them (29% each). 18 checks never spoke.
  So checks learned from one team's past are cheap and quiet, but do not carry the product alone. Tried after the fact, unproven: retire a check once it is wrong (61-63%). Details: `next/guards/PROTOCOL.md`.

- Owner: the point is not "did it matter" but how much of the uncertainty somebody answers for is on record. Counted at PostHog, 517 goals: at most 226 name a person, 158 a result, 9 speak of doubt and none gives a chance; 5 have a person, a result and a later answer.
  youk did not record it either. Added `own` (who, and how sure, before the build; `brief` refuses without it) and `account` (how sure people were against what came of it, never by person). Not shown: that people give honest chances.

- Test 20, does the loop close: PASS. In Healthchecks, a real product, two of two builds from a youk brief recorded both groups exactly and got the right verdict in all three hidden worlds (helps, nothing, harms). Two builds from the bare goal shipped the same panel to everybody, with no way to tell.
  First run of the tool with a live model; it showed three faults, now corrected. Customers were simulated, so this shows that the company would know, not that it earns. Next: real customers.

- Test 19, on GitLab's public experiments with real outcomes (72 settled: 53 kept, 19 taken out): FAIL. Knowing the company's past, a model picks winners no better than a coin toss (AUC 0.56; 0.55 without the past).
  So `next/bets` no longer says go or no beforehand. It writes the brief for the coding agent (`brief`) and judges the real counts (`measure`). Checked on a public retail test with 42,600 customers.
  Estimate at PostHog's size, with an assumed $200,000 a person: about $40,000 a bet, some $1.8 million a quarter on bets customers would turn down. Not a saving anybody has made.

- Built `next/bets/`: rebuilds what a software company bet on, what became of it and whether anybody said it worked, then reads next quarter's goals against that. Run on PostHog's public goals and code for 2026.
  517 goals: 89% of those that can be judged shipped; 158 named a result, at most 14 were ever answered in public. Changes per person rose from 13 to 47 a month. So the gap is not shipping, it is knowing whether it mattered.
  Test 18, the forecast of what will not ship: FAIL, 42% against 34% for a plain model, needed 10 points. Not shown: that following the advice pays; it needs one company for one quarter. Details in `next/bets/PROTOCOL.md`.

- Owner: too small; youk is for whole software companies. First yes is dropped (last version in commit 0986f37; its tests stay in `next/eval/first-yes/`). New aim: the loop a software company runs on, from what it bet on to whether that paid.
  Checked first: Amplitude's agent and PostHog's self-driving already go from product data to pull request, on small fixes. Open, as far as a short search shows: judging a quarter's larger bets, whoever or whatever built them.

- First yes is now a web app (`next/first-yes/app/`): the client opens a link on their phone, changes the version and says yes; the seller prices each change first. Works with any model. Tested with a stand-in model and two browsers; not hosted, no real client yet.
  Tests 16 and 17: would the client pick it? Our prompt FAILED twice, 2 of 12 and 7 of 12 (needed 8). The plain sentence ships. With real prices for all, a plain prototype tied with a written proposal, 6 of 12.
  Learned: the seller's own price and dates matter as much as something to touch, so the app now asks for them. Lead: it did best on software jobs, 4 of 4. Start there.

- The pick changed: winning the job matters more to these owners than unpaid extras, so the product is now `next/first-yes/`: client's words in, a first version they touch and correct, price, agreement.
  Built and used end to end with stand-in replies; not yet used by a real client. It counts quotes sent and won, and says stop after ten if it has not moved. The quote page stays as it is, not developed further.

- Test 15: can the changes a client later pays for be named before the quote? youk's prompt FAILED: 39% of 44 real changes in 17 public contracts, plain question 43%, generic checklist 16%. The prompt is dropped.
  Lead, not proof: asking about this job before the quote beats a checklist by 27 points, and those changes carried 59% of the extra money. One warning in five came true.
  Built on the plain question: `next/eval/quote/page/`. It records unpaid extra work as a share of price; keep it only if that halves over five finished jobs. Details in `next/eval/quote/PROTOCOL.md`.

- Test 14: does a build that is liked also move a computed business number? FAIL in three sealed exams: skill `next/both/` 6, 5 and 1 of 10 (needed 8). In the last one plain "build, let him react, correct it" did better, 3 of 10.
  Practice looked like 8 of 10 before the last exam and did not carry over, so invented businesses cannot settle this; it needs one real one. `both` stays out of the plugin.
  Held in all three: build, react, correct was never rejected (0 of 60 marks); asking questions first was (14 of 40). Details in `next/eval/sim/PROTOCOL.md`.

- Test 13: would showing several directions put the owner's next request on the table? FAIL: one 1 of 11, three 0, three separate agents 1. Guessing what he will say is finished as an idea.
  What is left: he spots a wrong thing once he can use it. `next/three-ways/` gives him three directions to click through before the build. A cold try worked in 63 seconds. Unproven until he uses it; rule in `next/eval/show/PROTOCOL.md`.

- Owner: the problem is one he has himself; people have to supply the direction that agents never question. Tested on his own past sessions from five other pieces of work (kept private): could a fresh agent raise his objection before he did? Bar set first: match 40% of direction changes, speak in at most 25% of moments he was content with. Two prompts, 33 moments.
  FAIL. The stepping-back prompt spoke at 9 of 11 direction changes but clearly made his point at only 3, and it spoke at 11 of 22 content moments. A one-line question: 6 of 11 and 8 of 22. Read by the session that ran it, not by a blind marker.
  Learned: about 1 in 6 of his replies changed the direction, and most repeated something he had said before. Next, untested: a few standing rules in his own words, measured by whether that share falls.

- Owner: we were in a local optimum; find the real one without adding sunk cost. Test 12 asked if agents need youk to serve an outcome instead of a request. Plain agents found the true cause in 10 of 10 once data, complaints and notes lay beside the code, so the stop rule ended it. No software was built.
  Learned: agents lack evidence, not judgment. Written up as a page, `docs/evidence.md`. Recommended: no more prompts, servers or tests on invented products. Not shown: that it holds on a real product.

- Owner: youk should be a developer with product instincts, not only a warner. Tests 10 and 11 tried that and failed: a longer text built slightly better but not enough (+11 of the 15 points needed), and the five lines gave +12 on goal-style requests, 4 above a plain "review your work" note. Three rewrites and a second reviewing agent did no better.
  Learned: text cannot supply what only use reveals. 5 of 28 regrets were foreseen by none of ten sets of builds. Next idea, untested: use facts from the running product. Not shown: any version that designs better than a plain agent.

- Owner: make this the right product and find the right fit. The front page now is the five lines; the old one moved to `docs/classic.md`. Fit read from tests 7 and 8 by kind and product type: `fit.md`. A paste-in critic was considered and not built, since agents already do that well when asked. Not shown: any fit with real people.

- Owner asked if a mid-size model can match the large one. Benchmark 9, same 25 cases: large 40% without youk, 72% with; mid-size 38% and 72%. With youk the mid-size model is 32 points ahead of the large one without. Not shown: anything about code quality.

- Owner kept youk and asked for a cheaper, better one. The cost was agents reopening the skill file, so the method is now five lines in AGENTS.md (`init` writes or updates them) and lessons moved to `LESSONS.md`. Field test 8, 25 fresh regrets, 100 builds: 33 / 34 of 50 against 12 / 13, +42 points, 8.6% more work, fewer useless warnings. PASS.
  Not shown: that real owners find the warnings useful. Next: the owner tries it in one project for two weeks.

- Field test 7 (2026-12-23), on working software: 40 fresh regrets, 160 builds, two model sizes. youk 50 / 49 of 80 against plain 28 / 29, +26 points (needed 10); 13.1% more tokens (limit 10%). FAIL under the rule. All of the gain is in warnings to the owner. Agents of tests 4 to 7 were also shown a message about customer value, on both sides; disclosed. Archive or keep: owner decides.

- six field tests on real mistakes from 15 public products (`next/eval/field`), pass marks set first. youk passed none: lessons from other projects changed 0 of 40 outcomes, planning first gave 32 of 40 right builds against 31.
  the owner asked for a product manager layer. asked for advice, an agent already gives that view. when nobody asks, making it advise itself first avoided 49% of real product regrets against 41%; the mark was 15 points. no more variants tried, on purpose.
  so the skill now does only that, lessons are optional and off, and the readme leads with the failures. fixed: `youk.py look | head` crashed. stage 1 of the old revival plan (owner tries it) is withdrawn.

- revival plan written (`revival-plan.md`) after a trial with 22 separate agents. a lesson that states common sense changed nothing (0 of 3). a lesson that contradicts the default, from another field, did: 7 of 8 with it, 0 of 14 without. one app, one lesson, both ours.
  so only surprises are offered now. also added: lessons drafted from git history, protection against cloned repositories planting lessons, a lock for parallel sessions, reading in a sandbox.
  not shown: real lessons on real work. that is stage 1, and it needs the owner.

- reset by the owner: build the most competitive youk. it is `next/`: one skill, one stdlib script, no server or hook. lessons from every project are offered before a feature, and git settles whether each call held, was reworked, or was declined and came back.
  tested on 6 made-up features, one run each (`next/eval`): a long planning method did not beat one plain sentence, so it was cut. planted lessons from other fields were matched and translated 6 of 6 by two model sizes. this replaces the hand test's verdict on engineering-hygiene lessons, not on lessons about how people and money behave.
  not shown: better features in real use. next: the owner teaches it five lessons and uses it on one real feature.

- new target: the moment before code is written. what the business and subject matter should change about the build, five lines at most, checked later. `next/before-you-build/SKILL.md` is the whole thing: one page, no server, no hook, any model.
  market read (prompt files): spec-kit and OpenSpec structure what the user said; gstack brings in outside market knowledge and flags past reverts, so it is the closest; none seen that scores its own planning calls. BMAD's analyst prompts and Kiro's own docs were not read.
  first test: two sample features, plain model against the page, same model and format, one run each, judged blind by the owner. pass: the page is preferred on both. otherwise it is not worth shipping as is.

- hand test of `premise.md`: FAIL. 10 stored lessons translated to 2 projects; the owner saw little transferable value in most, and gave no item counts. the store holds engineering hygiene, so translating it gives more hygiene. steps 2 and 3 of the premise do not start.
  owner's new target: consultant-level judgement across technical, business and subject matter. not built. next: one real decision, plain model against a structured method, judged blind by the owner.

- the stop call below covers youk as built, not its premise, which was never tested (G1 had 8% power and one-off tasks). the owner restated the premise: lessons that transfer between projects, any model, kept honest by an automatic loop. written up in `premise.md` with its limits and order of tests. all else is frozen. next: the hand test.

- claim replay on the owner's data: FAIL. 113 closing "tests pass" claims in 12 of 16 coding sessions: 65 backed, 10 with the gap admitted, 38 unclear, 0 not backed. bar was 1 in 10 sessions. unclear is a third, so a few could hide there, but inconclusive is not keep.
  call by the plan's rule: STOP youk as a product, the owner keeps the pieces they use. U4 to U7 do not start. waits for the owner's word; nothing is removed yet.

- `scripts/claim_replay.py` built: how often a closing "tests pass" had nothing behind it, from past sessions, nothing turned on. bar (1 in 10 coding sessions) and the stop rule are in the utility plan, set before the first run. next: the owner runs it.

- guard replay on the owner's data: 74 sessions, 7,694 shell commands. 32 safety hits went through, in 7 sessions: 17 .env reads, 10 pushes to and 5 commits on the default branch. 86 ms a command, 9 s a session for the guard, 24 s for all hooks. not labelled.
  recommendation: do not turn the guard on. Claude Code's own `permissions` rules cover .env reads through common commands and pushes that name main, at no hook cost; a git pre-commit hook covers commits on main. so labels would not change the call, and "youk is a guard" is not a core claim. overlap is read from the docs, not measured.

- the hooks went silent because the owner removed them: they cost more than they gave. that is a verdict on youk as shipped. they stay off until the value is shown, then one project, then global.
  next: `scripts/guard_replay.py` on the owner's past sessions. it needs nothing turned on. bars are in the utility plan, set before the first run.

- U1 second run, fixed tools: still FIX FIRST. correction: 29 sessions, not 40 (13 and 27 share some). the hooks recorded nothing after October while 75 transcripts exist, so `scripts/hooks_alive.py` now compares the two and tests each link. 2 cases from 75 transcripts (needs 15), so U4 does not start and nothing is spent.
  U3 call, by its rule: servers become OPTIONAL. a youk server tool beyond start and end was used in 1 of 29 sessions (rule: under 1 in 5). the servers' own log agrees and does not depend on the hooks: 488 calls in October, 10 in November, 0 in December. S12b, S14 and S15 are dropped. changing the default install waits for the owner's yes.
  U2: 19 blocks, 14 of them about PR wording and layout, 5 about .env or the default branch. the owner labels them (`value_report.py --guard-blocks`). next: why the hooks went silent.

- U1 first run on the owner's data: call is FIX FIRST. 40 sessions recorded (needs 10), 0 cases built (needs 15). the tools were partly blind, so no keep or cut call yet.
  fixed: corrections were stored with youk's own id, not the host's, so none could be matched to a transcript (broke S20 cases and S21 flags; the tests used the right id and hid it). Claude Code sends no exit code and names the time `duration_ms`, so passes and commits read as unknown. the report left out guard blocks. S21's pass would have demoted 57 of 216 entries, ".env" and secrets rules among them, for being silent; it now only lists them and only the owner demotes. `eval_cases.py --from-transcripts` finds past corrections locally.
  seen, not yet a call: youk's own skills fired about once; server calls seen by hooks are few. open: session_start p95 is 37 s to 800 s, cause not found. next: rerun U1.

- utility plan (`utility-plan.md`), asked for by the owner: vet usefulness at every step. order is now U1 real use, U2 guard, U3 servers, U4 S20 ablation, U5 S13, U6 E2, U7 cut and publish, with the keep and cut rules fixed in advance.
  why: G1 is the only comparison and is inconclusive at 1.20x cost, and S20 covers only the server-free plugin, so the servers had no test. S12b, S14 and S15 wait on U3. next: U1 on the owner's data.

- E2 tooling (branch claude/loving-cray-k9yuqm). verify-first: headless runs write nothing a later session reads, so memory on would equal off. owner chose a learn step: a no-tools turn after each task writes contracts from the task, hidden-test result and diff, under /learn's purpose text. control = same-length unrelated text in CLAUDE.md, length measured from the real hook.
  also fixed: the brief showed another project's active task, and a fresh session inherited the last one's. limits: 25 tasks make 4 sequences, too few for the design check; config-dir CLAUDE.md loading unconfirmed. next: mine more tasks, then the owner's pilot; then S13.

- S21 verified memory (branch claude/loving-cray-k9yuqm). consolidation pass, by hand only: confirmed by a guard block or a confirmed pattern; flagged by a later same-project correction (never demoted); demoted after 20 unconfirmed sessions, restorable. /learn states the purpose of memory and a "Verified by" line.
  found: contract lines carry no date, so they count from the first pass. a flagged rule was first being demoted too; fixed, a restated rule matters. next: owner runs it on real data; then E2.

- S20 tooling (branch claude/loving-cray-k9yuqm). arms = separate plugin folders (eval has only with-without); cases from the owner's corrections, replayed at the commit of the time, llm-judged; runner with the design check as a hard gate and a component table.
  real result fields read from one live eval load. that load ran because this environment has a credential: it spent $0.043 before its $0.01 cap stopped it. no paid run starts from here again without the owner's cap.
  open for the first pilot: CLAUDE_PLUGIN_DATA inside eval runs; state carry-over between runs. next: the owner's pilot, then S21.

- S17 lean pack (branch claude/loving-cray-k9yuqm). found: 30 of 52 skills call server tools, and the plugin hooks injected nothing and pointed at route_task, /done, session_end. so the plugin now ships the 20 server-free skills (scripts/lean_skills.py, ~919 always-on tokens, was ~2,403) and in plugin mode injects bench/arms/lean/no-server.md and nudges to the direction gate.
  youk-lite not generated: tests hold no-server.md to the lean rules and the youk-lite gate word for word instead. Windows CI job added. first run failed: jsonl_lock imported fcntl, so on Windows every hook failed to import (plugin and install.ps1 alike; the tap hid it). fixed with msvcrt.locking; second run green, install 2 s.
  queued: Read tool not in the PreToolUse matcher, so .env reads are only blocked from the shell.

- S17 packaging done (branch claude/loving-cray-k9yuqm). repo root is a plugin + its own marketplace; `/plugin install youk@youk` gives 52 skills and 7 hook events, no Docker, no MCP servers.
  plugin hooks keep state in `CLAUDE_PLUGIN_DATA` (cache replaced on update), read routes.yaml and default contracts from the install; explicit YOUK_ROOT still wins.
  CI: strict validate on root + `scripts/plugin_install_check.sh` (clean clone, install, real hook firing); it fails on the pre-fix commit. install under 1 s locally.
  decided: plugin skills, not MCP skills (protocol and SDK not there, off in -p/SDK/cloud). open: lean-only pack, youk-lite generated from the lean arm, Windows. do not combine with install.sh (hooks would run twice).

- S19 done (branch claude/loving-cray-k9yuqm). manifest passes `claude plugin validate --strict` (two ignored fields removed, one still claimed the containers read the Claude Code sign-in); CI runs it, pinned to 2.1.353, no sign-in needed.
  `CLAUDE_CONFIG_DIR` is followed by the installer, install_hooks, doctor, Makefile and host-side fallbacks; a `~` value is refused (a doctor run with one made Claude Code create `./~/cfg`, so it really is not expanded); a Claude Code install not at `<Claude dir>/youk` now stops instead of making dangling skill links.
  found on the way: hooks looked only in YOUK_ROOT and ~/.claude/youk, so any other install recorded nothing. they now use their own install first. per-turn prompt hook floor measured: 88 tokens, ratcheted.
  not run: the installer past the launchd step (macOS only). next: S17.

- plan review against Claude Code 2.1.333 to 2.1.353 and Anthropic's 2026 posts on memory, evals and harness design. new cards S19 (host-drift fixes), S20 (ablation with `claude plugin eval`), S21 (verified memory); S17 brought forward and no longer waits on G2; E2 now waits on S21.
  why: G1 showed no measured benefit, E1 cannot afford a comparison, and the harness post says find load-bearing parts by removing them one at a time. memory post: wrong notes persist and get trusted, fixed write rules cut the gain.
  host changes that matter: `../` from a plugin hook fails (2.1.335), skills from MCP are GA (2.1.353), `CLAUDE_CONFIG_DIR` stops `~/.claude` instructions loading (2.1.347), MEMORY.md is no longer strict instructions (2.1.348), new `Interrupt` hook event (2.1.335).
  next: S19.

- E1 closed without a comparison (branch vp/31-e1-close). the bare pilot ran 12 times over 4 multi-file tasks at 1.46 a run: 2 ceiling, 2 mixed. a comparison needs about 14 informative tasks for a 30 point effect and about 60 for 15, which does not fit his usage, so no more paid runs and E1c stops here.
  the sessions on this machine cannot stand in for it. 344 of 374 are paperclip agent runs and none of them call youk. of the 30 interactive ones 15 with youk and 5 without have 3 or more of his turns, and the pushback rate is 3.4 against 0.7 per 100 turns. the groups differ in task and size, so it shows nothing about benefit.
  next: let the event ledger fill from his own sessions and read the value report by arm. wiring youk into the paperclip runs is the open question.

- eval v2 split into phases (branch vp/21-eval-phases). usage is the constraint now, so E1 is four resumable phases (E1a to E1d) in the task graph and in the E1 card, each with what it leaves behind and how to resume. only E1c uses the model, and it runs in chunks of 3 tasks that append to one results file and skip finished rows.
  the derived docs the live install auto-updated (skill count 54 to 52) are committed here so the next pull is clean.
  next: E1a, the miner tier flag, skip-existing and the runner chunk flag. all free.

- the hooks were never running (branch vp/20-hooks-install). a probe run found 0 plugins and 0 hooks in claude code on this machine, because the installer symlinked plugin/ into ~/.claude/plugins and this version does not discover plugins that way. so the voice capture, event ledger, contract guard and session brief were all dead outside the battery.
  `scripts/install_hooks.py` now registers the hooks in settings.json with absolute paths, since the scripts import from servers/shared relative to their own location and a marketplace install would copy them away from it. idempotent, backs up first, removes only youk's own entries, and the installer, uninstaller and doctor use it. applied to the live settings on 2026-10-07 and a probe run wrote hook events.
  worth knowing: the UserPromptSubmit hook adds a generation frame to every prompt, which is context on every turn and works against the lean goal. not changed here.

- voice learning fixed (branch vp/19-voice-learning). the learned profile was written to `voice-{slug}-{register}.md` and nothing read it, because humanize reads `voice-profile.md`. humanize now loads both, and a test ties the skill text to the builder's path (`profile_path`). the measured numbers are writing targets only, never a gate.
  PR titles and bodies go through the commit voice gate in the PreToolUse hook (`gh pr create|edit`, inline, heredoc or `--body-file`), rule `voice-pr-text`. long quoted text and heredocs are masked before the git rules run, so a body that mentions `git push origin main` is not read as that command.
  `scripts/voice_report.py` prints the learned profile beside the 2026-10-06 baseline. there is no corpus on the live machine yet, since the hooks only load after the live install is on main. run it then.
  still open: only the chat register is captured, and the tell list is fixed.

- S12a built (branch vp/17-gates-as-code). `servers/shared/contract_guard.py`: 8 mechanical contracts enforced by PreToolUse on Bash, no model recall needed: commit or push to the default branch, force push (lease allowed), --no-verify, newly staged screenshot or secret file, printing .env, forced dependency installs. Ungated in bare, `YOUK_GUARD_OFF` per rule, a gate event `contract.<id>` per block; listed in `config/guardrails.yaml` and tied to the code by a test (22 tests on real git repos).
  Cost: no always-on tokens; the hook takes about 75 ms p50 as before for non-commit commands and about 200 ms for `git commit` (three git calls). Chosen to miss rather than falsely block: files are checked only when newly added, and only Bash is covered. Reading .env with the Read tool is not (a hook per Read costs a process start each); deny it in settings with `Read(**/.env*)`.
  Tool disposition: `check_voice` is enforced by the commit-msg hook, so it moved to the terminal list. `log_ab_exposure` and `mark_medium_risk_surfaced` stay full-arm-only on the test's list; the A/B pilot has 5 of 20 exposures and is dormant.
  Not done (S12b): ceremony order enforced by PreToolUse with a `next` field on tool results, and removing the legacy gate JSON files (needs a task-graph.db health check on the live install). Neither is needed to measure lean against full; both are real risk to the full arm.

- S11 built, not yet measured (branch vp/16-slim-always-on). Always-on 11,050 to 1,932 tokens (-83%), under the 3k G2 target. Skill descriptions 7,859 to 1,563 (52 rewritten to 25 words or fewer); template and AGENTS.md cut to the lean context (8 lines) and 8 lines; `compaction` and `session` moved to `docs/internal/` (they were listed every session and triggered nothing).
  Frozen: the pre-slimming template is `bench/arms/full/CLAUDE.md`, so the full arm stays what G1 measured; the runner reads it from there. Tests that pinned the old template now read the frozen file.
  Debt made visible: `check_voice`, `log_ab_exposure` and `mark_medium_risk_surfaced` were only reached by prose the lean template dropped; a test lists them as full-arm-only until S12 compiles or removes each.
  Not done: G2 (lean within 5 points of full on pass rate) needs the E1 design and the owner's budget decision; the saving is measured, the effect on results is not. Kill criterion: restore any trimmed element that costs more than 5 points.

- Eval research and design gate (branch vp/15-eval-design). G1 was a wasted design: 8% power at a 15-point effect, 12 of 14 tasks identical across arms, k=1. Research (`research-eval-design.md`, 11 findings with sources) and a native-overlap assessment (`mods-assessment.md`) written; 3 proposals queued in PENDING.
  Built: `scripts/sim/design.py` (triage, power, minimum detectable effect, cost, interim stop rule) and a gate in `run_battery.py` that refuses a run without a pilot and a design that can see the target effect. Contract saved. Cards E1 (eval v2) and E2 (compounding) added; S11 gets the lean-context rules.
  Not done: the M+ miner tier, the bare pilot, any new spend. Next paid run needs the pilot first and the owner's budget decision.

- G1 recorded (branch vp/14-g1-record). First real battery: bare vs full, 14 tasks, k=1, 28 runs, $25.95 notional (subscription), `bench/results/2026-10-05.jsonl`. pass@1 bare 0.57, full 0.64; paired +0.07 (+0.00 to +0.21); cost 1.20x; time 0.97x. Rule verdict: G1 FAIL (lower bound 0.00). Honest reading: inconclusive. One task (youk-12343343) is the whole difference; 13 of 14 identical.
  Data issues: bare youk-0313b9b1 timed out at 900 s ($0.00, understates bare cost); full youk-f9c1c0c8 quit after 8 turns; 4 youk tasks fail in both arms (likely unpassable from the prompt). Next: S11 and S12 per the gate. A rerun with k=3 would tighten the interval for about $75 notional; not done.
  Found on the way: plugin.json was invalid so hooks never loaded under --plugin-dir (#194); non-youk arms now get an empty MCP config (#195).

- S10 built, first real run NOT done (branch vp/12-replay-battery). `scripts/sim/run_battery.py` (clone at parent sha, hidden tests removed, `claude -p --output-format json` per arm in its own config dir, hidden tests restored and graded, one JSONL row per run, `--cap-usd` required, `--max-budget-usd` per run, resumable, rep-task-arm order) and `analyze.py` (task-level bootstrap, paired diff and cost ratio vs bare, G1 verdict, DECISIONS entry). `--dry-run` fake agent drives it end to end in tests. See `battery.md`.
  Spent: $0. Blocked on: dollar cap, Superpowers checkout, auth for the isolated config dirs. Unverified live: the exact `claude -p` JSON field names (`total_cost_usd`, `usage`, `num_turns`) and whether a fresh config dir can authenticate; the smoke test in `battery.md` step 3 checks both for under $5.

- S09 done (branch vp/12-replay-battery). `servers/shared/arms.py`; arm in {full, lean, bare}; every emitter (usage tap, prompt hook, session hook, server spans) reads it through `current_arm(root, slug)`; SessionStart writes `state/session-arm/{slug}` so container events carry it. Default arm is `full`; `YOUK_ARM` pins, `YOUK_ARM_MODE=randomize` hashes by session. Decision: not random by default, so ordinary work is never silently ungated.
  Hook behaviour per arm: full injects the server brief, lean injects `bench/arms/lean/context.md` (placeholder until S11), bare injects nothing and skips the Edit/Write and close gates. The server call still runs for every arm so the session counter advances.
  Cannot do: replace CLAUDE.md from a hook (it adds context only), so arms in the battery get CLAUDE.md through separate config dirs. Limit: two sessions open in one project share the arm slot.

- S08 done (branch vp/12-replay-battery). `scripts/sim/mine_tasks.py`, `bench/repos.yaml` (youk, stencil, canopy), `bench/tasks/*.yaml`: 22 mined and verified by running (pass at the commit, fail on the parent), 14 usable after fairness review: youk 6, canopy 6, stencil 2. All Python, bug-fix and small-feature heavy. 14 is above the kill-criterion floor of 12 with little margin; stencil is thin (13 commits).
  Fairness, in two parts. Automatic: prompt is the commit's subject and first paragraph with file names stripped; new names the hidden tests call are appended as an interface list (without them no arm can pass); a commit is rejected if its prompt names other new identifiers. Manual (Claude, 2026-10-05, stored in each task's `review`): 8 of 22 marked unfair because the prompt spells out the fix or the tests depend on text no prompt gives. `usable()` drops them; a remine keeps verdicts. the owner can overrule any with `review.fair`.
  Old youk history predates the lockfile, so youk tasks run with the host venv (`{python}` in repos.yaml); canopy needs `PYTHONPATH=src` and its own interpreter.

- Phase 1 follow-ups done (branch vp/11-phrases-and-tool-response). Phrase lists: there were two distinct lists plus a pasted test copy, not three copies; each now lives once in `servers/shared/phrases.py` (`PUSHBACK_PHRASES`, `LOOP_CORRECTION_PHRASES`, `CONTRACT_PHRASES`) and a test fails on any other definition.
  `post_tool_use.py` now reads `tool_response` (a dict for Bash), falling back to `tool_result`. Before this, `last_signal` in active_task.json was never filled from command output, so briefs showed an empty "last signal" for Bash.

- S06 done (branch vp/10-registry-gate). Phase 1 (S00-S07) complete. `tests/test_registry_gate.py`: stages must declare real_log, emits or untraced_reason; every hook script has an entry; every check_*_gate is in GATE_CHECKS; the tap matches `Skill`; no tool is orphaned (check moved from startup to CI).
  Registry is now 44 stages (5 hook entries added, subsystem `host-hooks`): 10 traced via ledger, 17 declared untraced with a reason, the rest have a real_log. `session_start_hook` added to the wiring allow-list (called by the host hook, never by name).
  Fixed on the way: `coverage-tree` frontmatter was invalid YAML; `verify` had `skill:` and no `name:`.
  Correction: `domain_edge_case_review.py` is not dead on main (nfr.py uses it); it stays.

- S05 done (branch vp/09-value-report). `make value-report` / `scripts/value_report.py [--by arm,week] [--json]`; export_stats points to it as the headline. 15 tests on ledgers with known answers.
  Counting rule: calls and corrections from `src=hook`; latency, gates, M+ task counts from `src=server`. Intervals only with 10+ sessions.
  Reported now: V1 corrections per M+ task and per session; V2 inputs (last test run green per session, failed runs, commits); V3 hook and tool latency and footprint; gate checks and blocks.
  Not measurable yet: first-pass acceptance (needs S13), tokens per task (no token events), repeat-gap rate (needs audit logs; enum events cannot identify a repeat). S09 must give server events an arm or per-arm M+ rates break.

- S04 done (branch vp/08-server-spans). `servers/shared/tool_spans.py`: `install_tool_spans(mcp, get_root, get_slug)` wraps every `@mcp.tool` at registration on both servers; a test asserts every registered tool is wrapped (core and code).
  Events carry `src=server`. Counting rule for the report (S05): call counts from `src=hook`, latency and errors from `src=server`. Server also emits gate (`nfr`, `challenge`, `intake`, `task_contract`, `proposal_backlog`, `set.<gate>`, `route.<size>`) and outcome (`task_done`, `checkpoint.<size>`, `session_end`) events.
  Task id: only where a call carries one (set_gate, mark_task_done), hashed. Other events join by session (`<slug>-<counter>` hashed) and time; a persisted current-task was left out until a report needs it. Wrapper overhead under 2 ms per call (asserted).
  Not live: the running youk-core must restart to pick this up (it is a live bind mount, so merge-then-restart).

- S07 done (branch vp/07-contracts). `servers/shared/contracts.py`: `project_contracts`, `global_contracts(root, cap)`, `effective_contracts`, `classify_contract`; session.py, compaction.py and the hook utils all call it. `effective_patterns` moved there (global_contracts.py re-exports it).
  Fixed: brief said "none saved" beside "Active contract". The plan line is gone; the brief counts global contracts; `verbatim_lines` and the digest count global (top 10) plus project. PreCompact hook now injects defaults plus best-supported learnings, not the first lines of the rendered file.
  Real data (`scripts/classify_contracts.py --root ~/.claude/youk`): 208 unique contracts, 16 mechanical (ruff before commit, never commit screenshots, never read .env, branch before PR, never --force), 192 judgment. The 16 are the S12 compile candidates; review by hand first.
  Not done: the correction phrase lists at youk_hook_utils, server.py:458 and the test copy are still three copies; post_tool_use.py still reads `tool_result` (host sends `tool_response`).

- S01 done (branch vp/06-footprint). `make footprint` / `scripts/footprint.py`; budget in `bench/footprint-baseline.json`, enforced by `tests/test_footprint_budget.py` (ratchet: template, AGENTS.md, skill descriptions).
  Baseline 11,050 tokens. Skill descriptions are 71% of it; largest: surface-options 359, adversarial-planning 276, forward-deployed-pod 230. S11 target: total at or under 3,000.
  Lower the baseline with `--write-baseline` whenever a card reduces it.

- S03 done (branch vp/05-hook-taps). `plugin/scripts/usage_tap.py` handles PostToolUse, PostToolUseFailure, SessionEnd; the prompt and session-start hooks emit correction and session events. Registered in plugin/hooks/hooks.json.
  Verified: PostToolUse carries `duration` and Bash `exit_code`; matcher `Skill` works; payload key names vary (`skill`/`skill_name`, `prompt`), so the tap accepts both. Not verified live: whether a failing Bash arrives as PostToolUseFailure; both paths are handled.
  Latency incl. interpreter: p50 41 ms, p95 45-54 ms with `python3 -S` (stdlib only), 57/67 ms without it. Budget 50 ms p95 is met on a good run and borderline on a noisy one.
  `hook` events are sampled 1 in 10 (field n=10 is the weight). events.py dropped dataclass/enum to stay import-light.
  Found, not fixed: post_tool_use.py reads `tool_result` but the payload field is `tool_response`; phrase lists are duplicated in youk_hook_utils, server.py:458 and tests (S07 should unify).

- S02 done (branch vp/04-event-ledger). `servers/shared/events.py`: `emit(root, slug, kind=, name=, ...)` never raises; `read_events(root, slug, since, kinds)` streams.
  Schema v1 kinds: tool, skill, gate, hook, correction, test, commit, outcome, session. Statuses: ok, fail, block. Session and task ids are hashed on emit.
  Shards: state/events/{slug}/{YYYY-MM}.jsonl. Append p95 0.12 ms (budget 5 ms). Registry entry `event_ledger_emit` has `real_log: null` because the log is sharded.
  Subsystem `value-instrumentation` added to the registry test. Environment: uv (S00 done) plus GNU make 4 for two Makefile tests.
