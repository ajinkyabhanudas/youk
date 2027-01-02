# Stress-testing the need (not the capability)

Everything else proves hunt *works* and is *cheap*. This asks the harder question a buyer actually asks: do I need it? Played straight, as the skeptic.

## The uncomfortable numbers

From the one product we ranked (a ticketing platform, 31 faults):

- **Self-fixed by the team themselves: 3 of 31.** These are our strongest proof that the faults are real. They are also our weakest need argument, because the team fixed them without us. For those, hunt's entire value is a head start of a few weeks, nothing more.
- **High-urgency AND still open: 1 of 31.** The "painkiller zone", a fault that genuinely hurts (a normal user, default settings, real loss) AND that the team had not caught on their own. One. A money-losing voucher bug their scanners missed.
- **Low-urgency, still open: 15 of 31.** True faults that lose nothing. A team can rationally ignore every one. Without ranking they are pure noise; with ranking they are correctly sent to the bottom.

So the honest shape of a run is: mostly vitamins, a rare painkiller.

## What this does and does not say about need

1. **The general-dev-team case is thin.** A healthy team found and fixed the serious bugs itself. If your team already does that within a sprint, hunt buys you a head start on edge cases, which is a vitamin. Ranking makes the vitamin tolerable; it does not make it a painkiller.

2. **The need rests on the rare find they would never catch.** That exists: one real, still-open, money-losing bug per product here, that the team's own eyes and tools had missed. The question is its *rate* and its *value*, and we have n of roughly one per product. That is an existence proof, not a demand curve.

3. **The cost change rewrites the math.** Hunting that one painkiller now costs about $0.16 of model time per run ([MODELS.md](../../next/hunt/MODELS.md)). A lottery ticket is a bad buy at $100 and a good buy at a cent. At near-zero cost, a low hit-rate on high-value faults can still clear, *if* the rare find is worth real money. That is the whole bet.

## Where the need is actually acute (segment hypothesis, untested)

Need is not uniform. It concentrates where the rare painkiller is expensive and where nobody will self-fix:

- **High-stakes domains:** payments, ticketing, health, crypto. One latent logic fault is material, and the few-week head start is incident risk, not tidiness.
- **Inherited, legacy, or acquired code:** no institutional memory, no one who will "just fix it".
- **Due diligence / M&A / security audit:** a one-time, deep, *proven* audit of a codebase you are about to buy or inherit. Here hunt's weaknesses stop mattering: "one-time" is the point, and "every finding carries a failing test" is exactly what a buyer's counsel wants. This may be the strongest-fit wedge, and it is a transaction, not a retention play.

- **Where need is weakest:** a well-run team on greenfield code that fixes its own edge cases in a sprint. Selling them a stream of mostly-vitamin findings is an uphill adoption fight against review fatigue.

## The honest gap

We have talked to no buyer. Demand is inferred from faults, not tested with a person who would pay, and that is a constraint of this environment, not a thing we checked and cleared. The strongest proof we *can* build without contacting anyone is the **rate of the painkiller find**: run hunt across many more products and measure how often it turns up a high-urgency, still-open, scanner-missed fault. One per product is a maybe; one per product *reliably*, in an acute domain, at $0.16 a run, is a business.

## Kill-criteria

The general-team need is falsified if, across the next batch of products: the painkiller-find rate stays near one and those finds are low-value, OR teams keep self-fixing the high-value ones inside a short window. If that happens, the honest move is to stop selling hunt as continuous assurance to dev teams and reframe it as a due-diligence instrument, where the need survives the test.
