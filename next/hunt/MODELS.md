# Which model? The cheap one. Here is the proof.

The benchmark against AI reviewers showed the detection is commodity: a capable model pointed at the right file finds these faults. That raises the question that decides the unit economics. If the intelligence is commodity, do you need a premium model at all, or does the harness get the same result from the cheapest one?

We tested it on the nine confirmed faults, the ones the teams later fixed. Same files, same no-hint review, but now a ladder of model tiers and of harness.

## The recall ladder

| Setup | Faults found |
|---|---|
| Capable model, one plain pass | 8 of 9 |
| Cheapest model, one plain pass | 6 of 9 |
| Cheapest model, one pass with decomposition | 7 of 9 |
| Cheapest model, a few diverse passes unioned | **9 of 9** |

A single cheap pass is worse than a single capable pass, as you would expect. But the gap is not a wall. Two things close it, and neither is a bigger model:

1. **Decomposition.** A cheap model skims a long file and drops things; on one file its plain pass returned nothing at all. Made to enumerate every function and every branch first, then attack each one, it recovered a fault its plain pass had missed.
2. **Ensembling.** The faults a cheap pass misses are not the same ones each time. Re-running the cheap model a few times and taking the union recovered the last two, each of which then showed up in more than one pass. Recall adds up across cheap samples. The union reached nine of nine, one better than the single capable pass.

## Why the extra noise does not matter

A cheap model run hot produces more findings, and more wrong ones. That would sink a tool that reports opinions. It does not touch hunt, because hunt reports only a fault with a test that fails twice on a clean checkout, and **that filter runs the test, not the model.** The arbiter is the code's own behaviour, so it costs the same whichever model proposed the fault and discards a cheap model's false guesses for free. So the recipe is: let the cheap model over-generate, let execution prune. Recall from ensembling, precision from the test.

## The cost

Standard list prices, per million tokens ([Anthropic](https://platform.claude.com/en/docs/about-claude/pricing)):

| Tier | input / output |
|---|---|
| Haiku 5.5 (prompts under 100k) | $0.10 / $0.50 |
| Sonnet 5 | $2 / $10 |
| Opus 5.6 | $4 / $20 |

A whole-product review was about a quarter-million tokens whichever tier ran it. At a blend of those rates that is roughly:

| | Cost of one review | Faults found |
|---|---|---|
| One Opus pass | ~$1.60 | 8 or 9 of 9 |
| One Sonnet pass | ~$0.80 | 8 of 9 |
| **Four Haiku passes, unioned** | **~$0.16** | **9 of 9** |

The cheap ensemble finds as many or more, for roughly a fifth of a single mid-tier pass and a tenth of a frontier one. Run across a large codebase on a schedule, inference is the recurring line item, and this is where the saving lands.

## The value, stated plainly

hunt's worth is not a cleverer model. It is a harness that holds both halves of the work itself: recall, from decomposing and sampling a cheap model until the faults surface; and precision, from an executable test that the model never sees the result of. So the tool is genuinely model-agnostic, it rides the cheapest tier available, and it is not locked to a premium model whose price a vendor controls. The frontier gets the headlines; the floor does the work.

## The honest limits

- Nine faults on two products is a small sample. The ensemble reached nine of nine here; it is not a guarantee that four cheap passes clear every fault on every codebase. Some faults will need more passes, and some may resist a cheap model until a stronger one joins the ensemble. The execution filter is what makes over-generating safe to do.
- The tiers here are stand-in models, not the paid reviewer products.
- Token volumes are measured; the split of input to output is estimated, so the dollar figures are the right order of magnitude, not invoices. The list prices are exact.
