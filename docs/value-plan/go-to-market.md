# Taking youk to market: the vision and the layers under it

This is the go-to-market read: not whether the tech works (the other value-plan files cover that), but
how an organisation would position, package and launch it, and what youk itself still needs to match
the story. Written straight, as the skeptic, like [need.md](need.md). Names, prices and dates here are
proposals to decide on, not settled facts. Each layer says what is decided and what is still open.

## The vision

Most software risk does not live in the change being reviewed. It lives in the code already shipped,
which no one reads again. youk's vision is that a team can point a tool at a product it already runs
and get back a short list of real faults, each proven by a failing test and ranked against how that
team itself behaves, with no false positives to wade through and no new dashboard to babysit.

Everything below has to serve that one sentence. If a feature, a price or a message does not, it is
off-vision and gets cut.

## Layer 1: category and wedge (decided)

youk is not another static analyzer and not another AI code reviewer. Both of those read a diff at
change time. The honest category is **post-merge fault hunting with proof**: an agent goes through
shipped code and keeps a fault only when a test fails twice for it.

Where the incumbents are weak, and why that is the opening:

- Diff-time tools (Sonar, Semgrep, Snyk, CodeQL, CodeRabbit, Greptile, Copilot) see a change once and
  never look at the merged code again. youk's ground is exactly the code they stop watching.
- SAST and AI reviewers are fighting false-positive fatigue. A finding that comes with a failing test
  is the answer to the complaint that sinks those tools inside real teams.
- None of them rank against a team's own escalation history. "The faults your own record says you drop
  everything for" is a sentence no competitor can say.

The wedge is not to fight Sonar head-on in the PR. It is to own the place they do not go.

## Layer 2: who we aim at first (decided: developers)

The initial audience is developers, not buyers. Two segments feel the pain most:

- **Developers on large, long-lived codebases**, where most of the product is shipped code nobody
  re-reads and a latent fault can sit for years. This is the core fit for hunting merged code.
- **Developers building 0-1 products**, often fast and with AI assistance, who ship code they never
  fully reviewed. They accumulate unread code quickly, including whatever their agent wrote, and want
  a cheap way to check what they shipped before it bites.

Developer-first is deliberate. The proof gate, a fault kept only with a failing test, is what earns a
developer's trust, and the free CLI is the wedge that gets youk into their hands. The buyers from the
suite ladder (engineering leaders, security teams, due-diligence firms) are not the first target;
they are where this expands once developers already trust the tool. The motion is land with
developers, expand to their leaders, not sell top-down cold.

The two segments pull in slightly different directions and that is the open sub-decision: the large
codebase needs onboarding that survives a real test harness and database, while the 0-1 builder needs
a run that works in seconds on a small app. Leading with the 0-1 builder is cheaper to satisfy and
rides the AI-written-code wave; leading with the large codebase is where the faults are most valuable.

## Layer 3: the narrative spine (decided)

- **One line:** youk finds the real faults in code you already shipped, each one proven by a test
  that fails.
- **Before:** your scanners flag the diff and drown you in maybes; the merged code, including what you
  and your agent shipped fast, goes unread.
- **After:** a short list from the shipped product, every item backed by a failing test, ranked in
  your team's own terms.
- **Three proofs:** the free scanners caught none of nine later-fixed faults and youk caught all nine
  (one a published CVE); the proof gate means almost nothing to triage away; ranking cuts the pile to
  the few a team's record says it cannot ignore.
- **Main objection and answer:** "agents hallucinate bugs." Correct, which is why nothing is kept
  without a test that fails twice on a clean copy.

## Layer 4: name and brand (open, decide)

"youk" is distinctive and ownable but says nothing about what it does, so it needs a descriptor
locked beside it until the name earns recognition. Options for the standing descriptor:

- "youk: post-merge fault hunting" (plain, category-defining)
- "youk: proof-backed code auditing" (leads with the trust differentiator)
- "youk: the bugs your reviews already missed" (leads with the pain)

Brand voice is already chosen by the trust work: plain, evidence-first, no hype, no hedging. That is
the right voice for a skeptical technical buyer and should hold across site, docs and launch posts.

## Layer 5: packaging and the suite ladder (decided shape)

The product spine already maps to a ladder, each rung evidence-backed:

1. **Hunt (free, open source):** the CLI as it is. Drives adoption and trust, and is the top of the
   funnel. It stays free.
2. **Team:** managed runs, the ranking and the team bar, the result as a readable report, scheduled
   re-hunts, and `again` watching for regressions. This is the first paid tier.
3. **Audit / due-diligence:** a delivered report for an inherited or acquired codebase, priced per
   engagement. The sharpest near-term revenue and the best proof generator.
4. **Enterprise:** self-hosted or VPC, SSO, multiple teams, and the self-improvement loop tuned to
   the org, with the proof gate still frozen and hand-governed.

The measure and benchmark pieces are not a separate product. They are the evidence layer that lets
every paid rung prove its own worth with the effective-fix-rate number.

## Layer 6: pricing shape (open, decide)

Anchor to value, not to seats, because the value is per codebase, not per developer. Options:

- **Per repository, per month** for Team: simple, predictable, matches where value sits.
- **Per engagement** for Audit: a fixed fee per codebase hunted and reported, the model due-diligence
  buyers already understand.
- **Per run metered** only as an add-on: metering agent runs invites gaming and punishes usage, so it
  should not be the primary lever.

The [value model](../../next/hunt/VALUE.md) already gives a buyer the arithmetic; pricing should sit
below the triage-saved floor it computes and leave the earlier-detection value as upside.

## Layer 7: the motion (decided direction)

1. **Design partners first.** Three to five teams in the acute domains, or one due-diligence firm.
   Run full hunts for free in exchange for the right to publish sanitized results and a reference.
2. **Proof as content.** Each sanitized hunt is a post: counts and classes, the CVE, the method, no
   named live targets (per [AGENTS.md](../../AGENTS.md)). The benchmark against free scanners is the
   hero asset.
3. **Bottom-up trust, top-down sale.** The free CLI earns credibility with engineers; the Team and
   Audit tiers are sold to their leaders on the report and the effective-fix-rate number.
4. **Channel later.** Due-diligence firms and security consultancies can resell the Audit tier once
   the report is repeatable.

## Layer 8: what proves it is working (decided)

North star is **effective fix rate**: of the faults youk surfaced, the share the team acted on. It is
Google's effective-false-positive discipline turned into a single honest number, and it is the metric
that both earns developer trust and proves value to a buyer. Leading indicators: time to first
result, faults-per-run worth reading, and re-hunt regression catches. This number is the next thing
to build into `measure`.

## Layer 9: the youk polish the story demands (the product work)

Positioning without the product to back it is a deck. To match the story above, in rough priority:

1. **Effective-fix-rate in `measure`** (proof of value; the north-star number). *queued.*
2. **A readable report as the output**, not a `found.md` dump: one page a leader reads, the short
   list with the test, the reason, and the tier. *the Team/Audit deliverable.*
3. **Onboarding that survives a real repo:** graceful partial runs when the full test harness or a
   database is not available, so first value does not require a day of setup. *the top adoption
   barrier.*
4. **The voice and docstring pass** so the codebase reads as built, not generated. *queued.*
5. **Cost and latency at repo scale**, measured and stated, not assumed.
6. **A handling path for live findings** (the responsible-disclosure pipeline) before any tier that
   surfaces third-party holes.

## Layer 10: honest risks to this plan

- The harness requirement (youk must run the target's tests) is real onboarding friction that
  diff-time competitors do not carry. Polish item 3 is the make-or-break.
- The category could be copied: an incumbent can add "hunt old code" in a quarter. The defensible part
  is the proof gate plus team-calibrated ranking plus the honest metric, executed well, not the idea.
- No one has paid yet. Until a design partner does, this is a credible plan, not a proven market.

## What to decide next

The audience is decided (developers first). What is left: which developer segment to lead with (Layer
2: large codebase vs 0-1 builder), the name descriptor (Layer 4), and the pricing lever (Layer 6).
The product polish (Layer 9) can start in parallel; its order is the first thing being decided.
