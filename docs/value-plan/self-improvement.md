# How youk improves itself, safely

The danger with a self-improving code tool is that it quietly tunes away the thing that makes it
trustworthy. youk's worth is proof and near-zero false positives. A loop that is allowed to loosen
the proof gate to "find more" destroys exactly that. So the premise is guilty until proven innocent,
and this note sets the fence before the loop.

## The premise, stress-tested first

**Our own cautionary tale.** The product youk grew out of had a self-improvement loop: audit to
self_heal to proposal to apply. It optimised internal scores and never showed external value, so it
was retired. That is the default failure of self-improving systems: with no outside oracle they
drift into measuring themselves and call it progress.

**What makes it innocent here.** hunt has a real, external oracle that most tools lack: `again`
bisects each fault to the team's own later fix commit, and `bar` already trains leak-safe on history
before a cutoff. So youk can score itself against something falsifiable: did the team, independently,
fix this?

**The line that keeps it safe.** The loop may change how youk FINDS and how it RANKS. It may never
change how youk PROVES. The fails-twice gate, the drift filter and the tier definition are the
constitution: hand-edited, with their own review, never auto-tuned. Fence the constitution off and
most of the danger is gone.

**Verdict.** A free-form "youk rewrites itself" loop is the retired mistake. A narrow loop anchored
to team-fix ground truth, proposing bounded changes to finding and calibration only, is both
defensible and a compounding moat, because the ground truth accumulates and is external.

## The loop

**1. Know an update is needed (detection).** Every trigger is an external metric crossing a line,
never a self-report: a miss (the team fixed code we swept and never flagged), noise (a surfaced class
the customer keeps rejecting), calibration drift (the learned bar stops matching behaviour), a
coverage gap (a class we have no category for, or a stack we cannot run), cost drift.

**2. Figure out what to update (attribution).** Replay the miss through the pipeline before touching
anything: did the finder propose it? did it survive fails-twice? did rank or bar bury it? could the
harness run it? You only change a mechanism you can attribute a measured failure to.

**3. Update it (gated).** Propose a change to one mechanism as a diff. Validate on a frozen,
held-out corpus with known team outcomes before adoption; adopt only if it improves the target
without regressing precision. Built for the bar: `next/hunt/benchmark.py` freezes which classes the
team escalated in a window after a training cutoff, then trains the current and the proposed bar on
history strictly before that cutoff and scores each against the frozen future, adopting only when
recall rises and precision holds. The cutoff is fixed by the frozen split, so a variant cannot train
into its own test set. A human approves finding and calibration changes; proof-gate and tier changes
are never in that queue. Version every change, tie it to the run that justified it, roll back if live
precision drops.

## Second-order failures we design against

- **Goodhart.** Optimising recall against "the team eventually fixed it" pulls youk toward
  only-what-teams-fix and away from the floor, which exists for what teams ignore but should not. The
  floor is exempt from the recall loop; it stays hand-governed.
- **Feedback contamination.** A fix the team made because youk surfaced it is not clean ground truth
  for recall; counting it grades youk against its own influence. Handled: `measure raise` records the
  day a finding was surfaced, and `score` keeps fixes the team made after that out of the recall
  oracle, reporting them as confirmed influence instead. With no raised dates, the oracle is marked
  uncleaned rather than quietly inflated.
- **Reflexivity of the bar.** Once a customer acts on youk, their fix history reflects youk's
  influence. Keep a pre-youk baseline and weight organic history.
- **Tuning the drift detector.** The flaky-versus-real judge is a mechanism too; if it is ever
  auto-tuned, precision rots silently. It stays in the constitution.

## What is built

`next/hunt/measure.py` is the first and safest piece: self-measurement, not mutation. Given a hunt
folder and the repository, it scores hunt against the team's own fixes since the cutoff:

- **confirmed:** faults we surfaced that the team then fixed (we were right),
- **recall proxy:** team fixes since the cutoff in code we flagged versus missed, each miss
  attributed to breadth (never started near it) or depth (started near it, found nothing),
- **calibration gap:** classes the team escalated after the cutoff that the bar never learned,
- **proof robustness:** how many proofs went stale, routed to a human, never an automatic change.

To keep that recall honest, `measure raise` records the day a finding was surfaced to the team, and
`score` then separates fixes the team made after we raised them (youk-prompted, reported as confirmed
influence, kept out of recall) from the ones it made on its own. With no raised dates the oracle is
marked uncleaned, never silently inflated.

`score` writes a queue of bounded, human-approved proposals, each to one mechanism, and changes
nothing. Every proposal carries `touches_proof_gate: false`, and the report states the gate is frozen.
`tests/test_measure.py` holds the invariants, including that `score` only reads the book.

`next/hunt/benchmark.py` is the adoption gate for a bar proposal: it scores the current and the
proposed bar on a frozen, held-out window the change never trained on, and returns adopt only when
recall rises without precision falling. It reuses `hunt.learn_bar`, so it cannot drift from the
mechanism it judges, and it only reads history. The finder and the ranker need agent runs and judge
answers to score and are not benchmarked yet. `tests/test_benchmark.py` holds its invariants.

The valuable, safe majority of self-improvement is this measurement plus a proposal queue a human
approves. Auto-apply is the risky minority and waits until the measurement has earned trust.
