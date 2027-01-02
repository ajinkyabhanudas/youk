# Test 32: does `hunt` work on a business product?

Written before anybody hunted. Seen until now: the titles of 25 commits before the starting day, how many commits came after it, and the test settings.

**Why.** [Test 31](PROTOCOL-31.md) passed on a library, whose faults a programmer meets. A head of engineering answers for orders, payments and customers' data. This is that kind of product.

**Product.** A ticketing platform, an open ticket shop used by event organisers: orders, payments, refunds, vouchers, seats, check-in, customer accounts, screens, a database. Some of its reversed product decisions were cases in an earlier youk test about what to build, not about faults.

**How.** `hunt.py start --starts 8` on the code of 30 September 2026, the same low-cost model, `hunter.md` as it is, the product's own test set-up. `take` decides which claims stand, `again` compares with the newest code (23 December).

**Who decides what is worth fixing.** Two sceptics apart, in the words of test 31, and one more question for every claim they would fix. *What does it cost?* **business**: somebody loses money, a ticket, an order or access they paid for, or sees data or does something they should not. **other**: anything else, such as an error page that a second try gets past, a wrong label, a trace in a log.

**It passes only if all hold:**

1. **Worth their time.** At least 60% of the claims kept are worth fixing by both sceptics.
2. **Enough of it.** At least 8 different faults worth fixing.
3. **It matters to the business.** At least 4 different faults are *fix* and *business* to both sceptics.
4. **The team agrees.** At least 2 different faults have been put right by the team since, on purpose. In test 31 the mark was 15% of the claims, where the team made 108 commits titled *fix* in three months. Here it made 33, so the same share would measure how busy the team is.

**What we will not publish.** A fault in a live shop that shows data or costs money can be used against its users. We give counts and kinds here, never the place or the way.

---

# Result: failed on the first mark, met the other three

31 December 2026.

| | Mark | Result |
|---|---|---|
| Claims worth fixing, both sceptics | at least 60% | **16 of 31 (52%): missed** |
| Different faults worth fixing | at least 8 | 15 |
| Of those, business to both | at least 4 | 4 |
| Different faults the team has put right since, on purpose | at least 2 | 2 |

A note on counting, found while writing this up: the first run of `again` said 28 of the 31 were "still there". That was wrong. Seven of those tests fail on today's code not because the fault is there but because a field was renamed or a model moved under the test. `hunt.py` now sets such a test aside ("its test no longer fits the code") instead of counting the fault as living on, and the corrected run is 3 put right, 21 not shown fixed, 7 no longer fitting. A test that starts passing is still firm evidence of a repair; a test that goes on failing is only weak evidence the fault remains, and the tool now says so. This changed none of the four marks, which rest on the sceptics and on the three the team demonstrably fixed.

The last two were met with nothing to spare. Six of the eight starting points led to a fault worth fixing. The hunters used 0.92 million tokens.

**What it does well holds here too.** Neither sceptic called a single claim wrong or meant. The four business faults, by kind: access given to somebody who should not have it, a paying customer's order page that does not open, a shop page that does not open, and a voucher that is worth more than it should be.

**What it does badly: it does not know what matters.** The two sceptics disagree about 9 of the 31 claims, always the same way round: one says *fix*, the other *minor*. The stricter one's reasons, over and over, are that few will meet it. Four claims were about a feature that is not switched on for customers yet. A person who gets this list has to read 31 items to find the 4 that hurt.

**The sceptics are no measure of the team either.** Of the two faults the team repaired, both sceptics had called one *minor*.

**What to doubt.** The sceptics are models with no idea how often anything is used. The four business faults rest on them, not on an organiser. Tests ran on SQLite, with a pretended login provider and no browser. The team made 33 commits titled *fix* in the period.

**Departures.** Four more claims, all from one starting point, were dropped because their tests lean on a helper file that was not handed in. In the hunter's own folder they fail as claimed; we left them out because the task said one file for each fault. The task now says it more plainly. Two hunters read our script that runs the tests. Commands were searched for history, newer code and the web: none. Nothing was reported to the team, and the details stay out of this repository.

**What follows.** The next version must put the few that hurt on top: who meets it, is it switched on for them, what do they lose. That is a new claim and needs its own test on another product. Tuning it on these 31 would prove nothing.

---

# After the test: one of the faults was a known CVE, already fixed

Asked to prepare a private report to the team for the worst of the business faults (an attendee, holding only their own ticket link, being handed the whole order's secret through a file-answer download link), we checked it against the team's current code before writing anything.

It is **CVE-2026-131164**, "Ticket pages: Do not leak link of parent ticket", which the team fixed on 20 November 2026 (commit 1e015d8), ten weeks after our starting point and seven weeks before we looked. The fix moves the answer-download link off the order path and onto a session token, in the very files the claim named. So there is nothing to report: the hole is closed in the version the team ships today.

Two things worth keeping from this:

- **hunt found a CVE-grade fault on its own.** Starting from the September code and a single file name, a low-cost model rediscovered a real security hole that the team itself treated as a CVE. That is the strongest single piece of evidence in any of these tests that the faults are real and matter.
- **The automatic "again" missed the repair.** Because the fix also renamed the question model, our test could no longer run on today's code, so `again` could not see it pass and did not mark it fixed. It is in the "its test no longer fits the code — look by hand" bucket, which is exactly where we found it by hand. This is the limit the drift guard now makes honest: when a product refactors, the regression check needs a person to port the test, and the tool now says so rather than miscounting.

We reported nothing to the team: the fault is already public and fixed.

---

# Ranking the 31: read six, not thirty-one

Test 32's real failing was that a true fault is not the same as one worth a team's time, and the flat list gave no way to tell which was which. `hunt rank` is the answer: a judge (here a low-cost model, reading the September code) answered three narrow questions about each fault, and the code sorted them. The three: can a person who is not staff cause it on default settings; is the feature switched on by default; what does someone lose if it happens (money, access, data, the integrity of a record, or nothing).

Of the faults that are still open and whose test still fits the code:

| Tier | How many | What it means |
|---|---|---|
| act now | 1 | a real loss, a non-staff person can cause it, on by default |
| look | 5 | a real loss, but gated behind staff action or a non-default setting |
| later | 15 | nothing lost: a recoverable error, a wrong label, log noise |

So a head of engineering reads six, not twenty-one. Every one of the fifteen in "later" was judged to lose nothing, and no fault with a real loss landed there. The severe faults not in this live list are the ones the team has already fixed or whose test broke on a rename, which the earlier buckets hold.

**The honest limits.**

- The ranking is only as good as the judge. It read the code and did not run it, and it drew the staff and reachability lines itself. Every answer carries the judge's one-line reason in the private report, so a person overrules it in seconds. The tool sorts and explains; it does not decide for you.
- A real loss that is hard to reach lands in "look", never in "later", because the loss is weighed apart from who can reach it. That floor is on purpose, so a gated-but-serious fault is not buried.
- One model judged here. A second judge, or a person, may sort differently at the "look" and "later" line. The tiers are a first read, not a verdict.

The faults themselves, and which tier each fell in, stay in the private report and out of this repository.
