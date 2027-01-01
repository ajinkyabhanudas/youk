# Measuring the unignorable-miss rate (how often the detector should speak)

The need test ([need.md](need.md)) said the product's worth turns on how often it finds a fault that clears a team's own bar and is still open. The priority detector ([priority-detector.md](priority-detector.md)) is how we count that. This is the count so far, leak-safe: train on each team's fixes before the base date, score faults found at the base, never use the later window to train.

## Two products

| Product | Kind | Escalations in its pre-base history | Bar it revealed | Still-open faults that clear it |
|---|---|---|---|---|
| A | ticketing and payments | many (dozens of security releases) | access, crash, data, integrity, security | 6 of 21 live |
| B | a web framework library | two, ever | none above the confidence threshold | detector abstains |

## What the two cases say

The detector is loud where a team has a real record of escalating faults, and silent where it does not, and those are the same places need is high and low. Product A cuts security releases often, so its bar is well-defined, and six still-open faults sit in classes it treats as drop-everything. Product B, a library, has escalated a fault to an advisory twice in its whole history, which is not enough to claim a bar, so the detector declines to name anything "unignorable" in the team's voice. That abstention is the point, not a failure: a generic rank would have waved eleven "act now" faults at that team, and the detector refuses to manufacture an urgency the team's own record cannot support.

So the unignorable-miss rate is not one number; it is a number per team that only means something where the team escalates enough to have a bar. The market that has a bar is the market that needs the tool.

## Found and fixed while measuring

Product B lands its security fixes as advisory merge commits rather than fix-worded commits. The miner was dropping merges and requiring a fix word, so it missed that signal entirely and first reported zero escalations. Fixed: an escalation marker now qualifies a commit on its own, merge or not. The corrected count for B was two, still below the bar, but for the honest reason rather than a bug.

## Honest limits

- Two products is not a rate. A real rate needs the full hunt run on more products, and it should be weighted to the acute domains where a bar exists at all: payments, ticketing, health, anything where a latent fault costs money or exposes data.
- The judge that weighed product B marked almost every fault reachable, which inflated its generic tiers. That is a judge-calibration issue, separate from the detector, and it is why the tier counts for B should be read with caution. The bar result does not depend on it.
- The confidence threshold (how many escalations make a class a bar) was left at its default and not tuned to produce a result. Lowering it would have handed product B a thin security bar; that would be fitting the knob to the answer, so we did not.

## Next

To turn this into a rate worth quoting, run the full pipeline on a handful more acute-domain products and count, each time, the still-open faults that clear the team's own bar. That is a real compute and time spend per product, so it is a decision to take deliberately, not a thing to spray across repositories.
