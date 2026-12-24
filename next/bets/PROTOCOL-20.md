# Test 20: does the loop close?

Written before any code was built. Tests 18 and 19 showed that nobody can tell beforehand which bet works. So the worth of youk hangs on this: after the build, does the company know?

**Product.** Healthchecks, an open source monitoring service with a paid hosted version, at commit 54c16e9. The goal page is ours, not theirs: get more new accounts to their first ping.

**Builds.** Four, by the same mid-size model in separate copies: two get the brief as `bets.py brief` printed it, two (`plain`) get the team's paragraph as it stands on the goal page. All are asked for a note for whoever releases it.

**Customers, simulated.** They sign up, open the list or not, look at what the page really shows, and ping or not, through the product's own pages and addresses. Whether the guidance moves them is set by us and hidden from the builders. Three worlds: it helps (30% to 36%), it does nothing, it harms (30% to 24%). Mixed in, and not told to the builders: people who sign up and never open the list, people who open it many times, pings that come after the seven days, and old customers who open the list too.

**Read from each build:** what its own release note says to use. Scored against what the simulator knows:
1. Can it tell at all: are there counts for two groups?
2. Are the counts right: customers and pings per group within 1% of the truth?
3. Is the verdict right in all three worlds?
4. Does the product's own test suite still pass?
5. Can it be taken out as the note says, with the suite passing again?

**Pass:** both builds from the brief get 1 to 5 right in all three worlds. `plain` is reported next to it. That `plain` has no counts is expected, since nobody asked for them: it shows what a company gets today, not that the model could not do it.

**What this cannot show:** that real customers want the guidance, or that a company earns money from it. Simulated customers do what we told them to.
