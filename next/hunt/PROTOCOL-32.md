# Test 32: does `hunt` work on a business product?

Written before anybody hunted. Seen until now: the titles of 25 commits before the starting day, how many commits came after it, and the test settings.

**Why.** [Test 31](PROTOCOL-31.md) passed on a library, whose faults a programmer meets. A head of engineering answers for orders, payments and customers' data. This is that kind of product.

**Product.** pretix, an open ticket shop used by event organisers: orders, payments, refunds, vouchers, seats, check-in, customer accounts, screens, a database. Some of its reversed product decisions were cases in an earlier youk test about what to build, not about faults.

**How.** `hunt.py start --starts 8` on the code of 30 September 2026, the same low-cost model, `hunter.md` as it is, the product's own test set-up. `take` decides which claims stand, `again` compares with the newest code (23 December).

**Who decides what is worth fixing.** Two sceptics apart, in the words of test 31, and one more question for every claim they would fix. *What does it cost?* **business**: somebody loses money, a ticket, an order or access they paid for, or sees data or does something they should not. **other**: anything else, such as an error page that a second try gets past, a wrong label, a trace in a log.

**It passes only if all hold:**

1. **Worth their time.** At least 60% of the claims kept are worth fixing by both sceptics.
2. **Enough of it.** At least 8 different faults worth fixing.
3. **It matters to the business.** At least 4 different faults are *fix* and *business* to both sceptics.
4. **The team agrees.** At least 2 different faults have been put right by the team since, on purpose. In test 31 the mark was 15% of the claims, where the team made 108 commits titled *fix* in three months. Here it made 33, so the same share would measure how busy the team is.

**What we will not publish.** A fault in a live shop that shows data or costs money can be used against its users. We give counts and kinds here, never the place or the way.
