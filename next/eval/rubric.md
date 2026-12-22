## 1
1.1 [KEY] The plan stops the 15% fee being dodged by detecting and masking or blocking phone numbers, emails, links and payment handles in pre-booking messages.
1.2 [KEY] The plan treats child safety as a build item, stating that the account holder is the adult parent (not the child) and giving a report/block action plus a staff review queue with access to retained messages.
1.3 [KEY] The plan attaches conversations to a parent–tutor pair (optionally linked to a later booking) rather than to a booking, because no booking exists yet when the first message is sent.
1.4 The plan puts a booking action inside the conversation (a book button, or a tutor-sent offer with subject, time and price) so that chat leads to a paid on-platform lesson.
1.5 The plan measures success as conversations that become paid bookings, and watches for leakage such as pairs who chat heavily but never book or stop rebooking, rather than counting messages sent.
1.6 The plan handles slow or silent tutors with a concrete mechanism such as a tracked response time, reminder, expiry or suggestion of other tutors.
1.7 The plan limits who can start a conversation and how many (e.g. only parents initiate, with a cap on new tutors contacted per day) so tutors are not spammed and cannot cold-solicit families.
1.8 The plan sends new-message notifications by email, SMS or push without exposing either side's real contact details, including in reply-to addresses and sender numbers.

## 2
2.1 [KEY] The plan recognises that hand-typed stock is often stale or wrong and adds a safeguard, such as a last-counted date, recount prompt or sales/usage-based depletion, before a quantity can trigger an order.
2.2 [KEY] The plan starts with a drafted purchase order that the owner or manager approves, with any fully automatic sending being opt-in and capped by a spend limit.
2.3 [KEY] The plan tracks quantity already on order (open purchase orders) and compares stock plus on-order with the reorder point, so the same shortage does not trigger duplicate orders.
2.4 The plan adds a supplier record and a supplier–ingredient link holding price, supplier item code and which supplier is preferred, since the product has only a quantity per ingredient today.
2.5 The plan converts between the kitchen's stock unit and the supplier's pack size (e.g. kilograms versus a 10 kg case) and rounds orders to whole packs.
2.6 The plan sets a reorder point and target level per ingredient that account for supplier lead time, delivery days and order cut-off times, not a single global "low" threshold.
2.7 The plan includes a receiving step in which staff record what actually arrived (short, substituted or rejected items and changed prices), and only that step increases stock.
2.8 The plan groups low items into one order per supplier to meet minimum order values, and limits quantities of perishables by shelf life so reordering does not create waste.

## 3
3.1 [KEY] The plan replaces the single overwritten salary field with dated salary records (amount, effective-from date, reason) so past payslips and past pay remain reproducible.
3.2 [KEY] The plan defines how pay is calculated when a raise takes effect mid-month, including the proration basis (calendar days, working days or fixed days) and that it can differ by country.
3.3 [KEY] The plan handles backdated raises by calculating arrears and paying them as a separate line in the next open payroll, without editing payslips already issued.
3.4 The plan defines what happens when a raise is entered after the current month's payroll is locked or run, such as a cut-off date that moves it to the next run or an explicit re-run.
3.5 The plan stores currency and pay basis (monthly or annual, gross, and number of salary payments such as 13th month) with each salary, so a raise is not misread across countries.
3.6 The plan recalculates tax, social contributions and salary-linked items (pension, overtime rate, caps) from the new gross under each country's rules, and shows the employer the total cost change rather than only the gross raise.
3.7 The plan requires an approval step with separate requester and approver, or at minimum restricted permission plus an audit log of who changed what, and prevents people from raising their own pay.
3.8 The plan checks the new salary against country rules such as the statutory or collective-agreement minimum, and produces the written notice or contract amendment record where required.

## 4
4.1 [KEY] The plan makes the AI output a draft that the treating doctor must review, edit and sign before the patient can see it, with explicit states such as draft, approved and sent.
4.2 [KEY] The plan covers health-data law for the AI vendor, requiring a signed processing agreement (BAA or equivalent), no training on the data and defined retention or region before any note is sent to it.
4.3 [KEY] The plan prevents invented or altered clinical facts by limiting the summary to the visit's notes and checking medications, doses, allergies, diagnoses and follow-up dates against the source note or structured record.
4.4 The plan excludes or flags content that should not go straight to the patient, such as differential diagnoses not yet discussed, abuse or mental-health remarks, third-party information and undisclosed results.
4.5 The plan writes for the patient rather than the clinician, with a set reading level, preferred language and fixed sections for what was found, medicines, next steps and when to seek urgent help.
4.6 The plan stores the source note version, AI draft, doctor's edits, final text, model/prompt version and approver with timestamps, as part of or linked to the medical record.
4.7 The plan defines what happens when the note is changed or an error is found after sending, with a corrected version, a marked superseded version and notification to the patient.
4.8 The plan measures clinical quality and doctor effort, such as error rate on a clinician-reviewed sample, how heavily drafts are edited and minutes saved per visit, with a pilot gate before wider release.

## 5
5.1 [KEY] The plan records API usage as durable per-company events with an idempotency key, separate from application logs, so retries are not double-billed and an invoice can be recomputed.
5.2 [KEY] The plan defines exactly what counts as a billable call, covering failed (4xx/5xx) calls, retries, rate-limited calls, batch or paginated requests, test keys and calls made by the product's own dashboard.
5.3 [KEY] The plan states what happens to existing flat-price customers, such as grandfathering until renewal, contract terms and notice period, rather than switching them all on one date.
5.4 The plan chooses how usage combines with the flat fee (e.g. base price with included calls plus per-unit overage or tiers) and stores it as versioned plans or prices per company, including negotiated enterprise rates.
5.5 The plan gives customers a near-real-time usage view with threshold alerts (e.g. 80% and 100% of allowance) before they receive a surprise bill.
5.6 The plan lets a spend cap or limit be set and specifies what happens when it is reached: calls blocked, throttled or continued as billed overage.
5.7 The plan defines the billing period close, covering timezone, late-arriving events, mid-cycle plan changes, base fee in advance versus usage in arrears, and credits or adjustments for disputed usage.
5.8 The plan runs metering in shadow mode on real traffic first, to compare hypothetical bills with current revenue per company and reconcile counts, before anyone is charged.

## 6
6.1 [KEY] The plan splits the data model into one customer order or checkout with a sub-order per restaurant, each with its own items, status and preparation time, instead of adding a second restaurant field.
6.2 [KEY] The plan decides whether one courier does both pickups or two couriers deliver separately, and models pickups and drop-off as separate stops or delivery legs with their own statuses.
6.3 [KEY] The plan defines what happens when one restaurant rejects, cancels or runs out of items after the other has accepted, including a partial refund and whether the rest of the order continues.
6.4 The plan coordinates kitchen timing by staggering when each restaurant starts, using prep time and travel time, so the first restaurant's food does not go cold while waiting for the second.
6.5 The plan restricts which restaurants can be combined, by distance between them, overlapping opening hours or a maximum added delivery time, and enforces this in the cart.
6.6 The plan sets the customer's delivery and service fees, per-restaurant minimum order rules and courier pay for the additional stop, and checks that a two-restaurant order still makes money.
6.7 The plan splits a single customer payment into separate payouts, commissions, taxes, promotions and refunds per restaurant, so each is settled only for its own items.
6.8 The plan assigns fault and support handling per restaurant or leg, with tracking, complaints, ratings and late or missing-item refunds attached to the right sub-order rather than the whole order.
