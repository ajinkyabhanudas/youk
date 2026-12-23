# Case 1
### Plan P
I'll build one text thread per parent and tutor, opened from the tutor's profile, with email notices and a child-safe, fee-aware design.

- **Leakage:** the 15% is at risk once they can talk. Mask phone numbers, emails, links and payment handles before the first booking. Log each hit; expect creative spelling.
- **Child safety:** adults only, no child accounts or private tutor-to-child channel. Keep messages, add report and block, and give staff a reviewed way to read reported threads.
- **Spam:** parents start threads; tutors reply only. Limit new threads per day.
- **Response time:** unanswered messages lose bookings. Show typical reply time and remind the tutor after some hours.
- **Booking path:** put "Book" inside the thread, so agreement turns into payment there.
- **Permissions:** check on every read that the user belongs to the thread; test that guessed IDs fail.
- **Success measure:** booking rate for parents who message versus similar parents who don't, plus reply time and blocked contact attempts.

Leave out for now: attachments, video calls, live typing, AI moderation.

### Plan Q
- A "Message tutor" button on each tutor profile, opening one thread per parent and tutor. Signed-in parents only.
- Text only. The thread stays after booking, so the history is in one place.
- The main risk is your 15% fee: chat makes it easy to arrange payment off the app. Before a booking exists, detect phone numbers, emails, links and payment handles, hide them, and tell the sender why.
- Children are involved. Only the parent account can message the tutor. Add report and block, and let your team read reported threads. Say this in the terms.
- Email the recipient about new messages, without putting contact details or reply-to addresses in the email.
- Limit how many new tutors a parent can message per day, to stop spam.
- A "Book" button inside the thread, so the conversation leads to a paid booking.
- Record messages sent, tutor reply time and messaged-then-booked rate, so you can tell whether this helps or leaks bookings.

Leave out for now: attachments, video calls, read receipts, group chats and automatic content moderation.

### Plan R
- A message thread between one parent and one tutor, attached to their bookings, so support can see the whole history in a dispute.
- Your 15% is at risk: chat lets both sides arrange lessons off the app. Before the first paid booking, I'll hide phone numbers, emails and payment handles, tell the sender why, and log each attempt.
- Lessons usually involve children. Messages can't be erased, either side can report or block, and staff can open reported threads. Only approved tutors can be messaged.
- A price or time agreed in chat isn't a booking. The tutor gets a "send booking offer" button that leads to the normal payment step.
- A parent who gets no reply leaves. I'll remind the tutor, then suggest other tutors, and show each tutor's typical reply time.
- From day one I'll record which threads become paid bookings, how fast the tutor replied, and whether contact details were attempted.

Leave out for now: attachments, group chats and student accounts, until tutors need to share work or students ask to join.

# Case 2
### Plan P
- Each ingredient gets a unit, a reorder point, an order quantity, a supplier and a pack size.
- When stock falls to the reorder point, the app creates a draft order, grouped by supplier.
- A person reviews and sends it. Nothing is ordered automatically yet, because hand-typed stock can be stale or mistyped, and a wrong order costs real money and spoiled food.
- Count what is already on order, so the same shortage does not trigger a second order every day.
- Show when each quantity was last updated, and flag old or unusually large changes on the draft.
- Round quantities up to whole packs and convert units in one place (for example, a 25 kg sack against grams used).
- Sending means an email or PDF to the supplier. Record who approved it and when.
- A "Delivery received" step where staff confirm what arrived, which adds to stock and closes the order, including partial deliveries.

Leave out for now: supplier integrations, fully automatic sending, demand forecasting, recipe-based stock deduction and price comparison.

### Plan Q
I'll build a reorder **suggestion**: when stock falls below a set level, a draft purchase order appears for the manager to approve and send.

- **No auto-send yet:** hand-typed counts go stale or get mistyped, and a wrong order of fish is money in the bin.
- **Stock position:** count stock already on order, or the same item gets ordered every day until delivery.
- **Supplier facts:** pack size, minimum order value, delivery days, cutoff time and price per ingredient.
- **Units:** "3" must mean kg, cases or bottles, with a conversion to the supplier's pack.
- **Levels:** owner sets minimum and target per ingredient. Allow temporary changes for holidays and seasonal menus.
- **Freshness:** show when each quantity was last counted; flag old counts instead of ordering from them.
- **Receiving:** one screen to confirm what arrived, including short or substituted items, which updates stock. Without it the loop drifts.
- **Safety:** one open draft per supplier, and sending twice must not order twice.

Leave out for now: demand forecasting, supplier integrations, point-of-sale and recipe depletion, price comparison.

### Plan R
- The app will prepare a draft order for a manager to approve. It won't send by itself, because hand-typed stock goes stale and a sent order costs money.
- Each ingredient records when it was last counted. An old count asks for a recount instead of suggesting an order.
- Kitchens count in grams or pieces; suppliers sell cases. Each supplier item needs a pack size, price, minimum order, delivery days and order cut-off.
- Stock already on the way counts toward what you have, so the same shortage isn't ordered twice.
- A receiving step records what actually arrived, including short deliveries and substitutes, and only then adds it to stock.
- The reorder level covers use until the next delivery plus a safety amount, capped by shelf life. Managers can raise it for busy days.
- I'll record what was suggested, what the manager changed and why, and every time something still ran out.

Leave out for now: automatic sending and sales forecasting, until managers are approving most drafts unchanged and you have sales data.

# Case 3
### Plan P
- A "Change salary" action with the new amount, an effective date and an optional reason.
- Replace the single salary field with a dated salary history. Each payslip uses the rate in force for its period, and past payslips never change.
- Currency comes from the employee's record. Store money as exact decimals.
- To start, allow effective dates only at the start of a future, unprocessed pay month. This avoids part-month and back-pay calculations, whose rules differ by country.
- If this month's payroll is already finalised, say which payslip will first show the raise.
- Only authorised admins can change salaries, and nobody approves their own. Log old value, new value, who and when.
- Let a scheduled raise be edited or cancelled until payroll runs for that month.
- Show the old and new amounts and percentage change before confirming. Check that tax and contribution calculations read the dated rate.

Leave out for now: back pay, mid-month proration, bulk raises, multi-step approvals, pay cuts and salary bands.

### Plan Q
- A raise will be a new pay record with amount, currency, pay period, start date, reason and approver. It won't overwrite the salary field; existing salaries become the first record.
- A start date in the middle of a month splits that month's pay. I'll show the calculation on the payslip.
- A backdated raise adds an arrears line to the next open payslip. Issued payslips never change.
- After the monthly run is locked, a new raise goes into the next run, and the employer is told before confirming.
- Some countries pay 13 or 14 salaries a year, so "monthly salary times 12" can be wrong. Each record states what was agreed and how many payments it covers.
- Before confirming, the employer sees old and new gross pay, estimated total employer cost, and the first payslip affected.
- Many places expect written notice of a pay change, so I'll generate a dated letter.
- Pay cuts won't go through this screen, since they often need the employee's agreement.

Leave out for now: bulk annual reviews and approval chains, until a customer raises many people at once or has separate approvers.

### Plan R
I'll build a salary change with an effective date, kept as history. The current single field gets overwritten, which would corrupt past payslips.

- **History:** each record has amount, currency, pay basis (monthly or annual), effective date, reason, who and when.
- **Mid-month:** prorate by a stated rule per country (calendar or working days) and show both parts on the payslip.
- **Backdating:** raises agreed late are normal. Pay the difference as a separate arrears line; never edit issued payslips.
- **Payroll cutoff:** after a run is locked, changes go to the next run. Say so on screen.
- **Country rules:** tax and contributions on arrears can differ. Have someone qualified in each country confirm, and check minimum wage.
- **Preview:** show old and new gross, net and employer cost before confirming.
- **Control:** salary-edit permission, nobody approves their own, and future changes can be cancelled.
- **Migration:** turn each existing salary into the first history record and confirm old payslips are unchanged.

Leave out for now: bulk raises, approval chains, pay bands, bonuses, contract letters.

# Case 4
### Plan P
- A "Draft patient summary" button on a finished visit note. The AI writes a short, plain-language draft.
- The doctor reads, edits and approves it. Patients never see an unapproved draft.
- The draft uses only that visit's note. Show the note beside it so the doctor can check medicines, doses, negations and follow-up dates, where mistakes can hurt people.
- Missing information stays missing. The AI is told not to add advice or diagnoses.
- Notes are health data. Send them only to an AI provider that has the required data agreement, does not train on them and stores them where your law allows. This must be settled before any real patient data is used.
- Flag content that may need care before release, such as a serious new diagnosis or third-party information. The doctor can remove it.
- Keep the draft, the approved version, the approver and the model used. Editing the note later marks the summary out of date.
- If generation fails, say so and let the doctor write it manually. Test on made-up notes first.

Leave out for now: automatic sending, translation, patient chat, voice transcription and summaries across several visits.

### Plan Q
I'll build a draft summary from the doctor's note, in patient language, which the doctor edits and approves before the patient sees it.

- **No unreviewed release:** a dropped "no" or a wrong dose can harm someone.
- **Stick to the note:** no added advice or diagnoses. Show note and draft side by side, and highlight medicines, doses and follow-up dates for checking.
- **Sensitive content:** notes may hold suspicions, third-party information or unshared bad news. Let the doctor exclude it, and never auto-send.
- **Data rules:** health data needs an AI provider with the right agreement, no training on it, known storage region and suitable patient consent.
- **Record:** keep note, draft, final version, approver and model version. Corrections create a new version.
- **Reading level:** short sentences, the patient's language only if the doctor or a qualified reviewer can check it.
- **Time:** if review takes longer than writing, doctors will stop or rubber-stamp. Measure edit time and edit amount.
- **Failure:** if the AI is down, the doctor writes it by hand.

Leave out for now: voice recording, translation, patient chat, coding and billing suggestions.

### Plan R
- The AI writes a draft. The patient sees nothing until the doctor has read and approved it.
- Doctors' notes contain guesses, shorthand and remarks about relatives. The draft leaves out unconfirmed diagnoses and other people's details unless the doctor adds them.
- Medicines, doses and follow-up dates come from structured records where you have them. Otherwise they're highlighted for the doctor to check.
- Each sentence links to the line of the note it came from. Unsupported sentences are flagged, especially a lost "no" or "not".
- A released summary is never silently edited. A correction creates a new version, and the patient is told.
- The doctor can hold a summary when bad news should be given in person, or when a parent or carer shouldn't see it.
- Patient data goes only to an AI provider under a suitable health-data agreement, with no training on it.
- I'll record approval time, how much doctors change, and corrections after release. Instant approvals with no edits may mean nobody is reading.

Leave out for now: translation and patient chat about the summary, until approved summaries prove reliable and patients ask.

# Case 5
### Plan P
- Keep the flat price. Add an included number of API calls per month, then a price per extra block of calls. I need your figures for both.
- Define a billable call: successful requests count; your server errors, rejected rate-limit requests and your own app's internal calls do not.
- Record each call with a unique ID, company and time, so retries are not counted twice and any bill can be explained.
- A usage page showing calls so far, the daily trend and the estimated extra charge.
- Warnings at 80% and 100%, and an optional spending cap the customer sets.
- Add the overage as a line on the monthly invoice through your existing billing system.
- First run metering silently for a full billing month. Use the data to set the included amount and see whose bill would jump.
- Existing contracts stay as they are until renewal or proper notice.

Leave out for now: per-endpoint prices, prepaid credits, volume tiers, real-time billing and replacing the flat plan.

### Plan Q
- First I'll count calls without charging, and show what each company would have paid. That exposes surprise bills before they happen.
- Existing companies stay on their flat price until their contract allows a change. New plans include an allowance, then charge per extra block of calls.
- You need a written rule for what counts. My default: don't bill your errors, repeated delivery of the same request, or calls from your own dashboard.
- Each call is recorded once with a unique ID. Records are never edited; mistakes are fixed with visible credit lines.
- Prices are versioned by date and can differ by contract, so old invoices can always be recalculated.
- Customers get a usage page matching the invoice, plus warnings at 50%, 80% and 100% sent to both the technical and billing contacts.
- Each company can choose a spending limit and what happens there: stop calls, or keep going and charge.
- The key number is how many companies' bills would rise sharply, and whether they reduce usage or leave.

One question: do current contracts promise unlimited API use?

Leave out for now: volume tiers and prepaid credits, until real usage shows a spread or larger customers ask.

### Plan R
I'll build usage **metering first**, then billing: an included monthly allowance in the flat fee, with a per-call charge above it. Confirm that model with whoever owns pricing.

- **What counts:** decide on failed calls, retries, your own app's calls, batch requests and test keys. Don't charge for your errors.
- **Accurate counting:** one record per request with a unique ID, so retries or replays never double-bill. Reconcile against gateway logs.
- **Existing contracts:** keep current customers on their terms until renewal or agreed notice.
- **Shadow period:** meter for a month or two without charging, to see who would pay what and set the allowance.
- **Bill shock:** usage page, alerts at 80% and 100%, and an optional spending cap. State what happens at the cap.
- **Invoices:** monthly period in a stated time zone, line items the customer can check, and your billing provider for tax and payment.
- **Price versions:** store which price applied to each period, so later changes don't rewrite old bills.
- **Disputes and sales:** support needs to see the calls behind a charge and issue credits.

Leave out for now: tiered pricing, prepaid credits, per-endpoint prices, real-time billing.

# Case 6
### Plan P
- One cart and one payment covering two restaurants, with at most two per order.
- Behind it, one customer order holds two restaurant parts, each with its own items, status and acceptance.
- One courier collects both. Offer the second restaurant only if it is close to the first and on a sensible route, so the first meal does not sit cooling.
- Time each kitchen's start so both finish near the courier's arrival. Show one honest delivery estimate.
- If one restaurant declines or cancels, ask the customer whether to continue with the other or cancel everything, and refund correctly.
- Split money by restaurant: each payout, commission, discount and refund. Decide the delivery fee and courier pay for the extra stop.
- The customer, courier and support screens show both parts. Check reports and anything else that assumes one restaurant per order.
- Release behind a switch for a few nearby restaurant pairs, and watch lateness and complaints.

Leave out for now: more than two restaurants, two couriers, scheduled orders and group ordering.

### Plan Q
I'll build this as one checkout creating **two linked orders**, one per restaurant, each with its own courier. It reuses today's flow and avoids a detour that leaves food cold.

- **Expectation:** say clearly that food may arrive at different times, with separate tracking.
- **Fees:** decide who pays the second delivery, and check margin. Apply each restaurant's minimum order.
- **Payment:** one charge for the customer, split per restaurant, with partial refunds.
- **Partial failure:** if one restaurant rejects or closes, let the customer keep or cancel the other. Ask restaurants to accept before either starts cooking.
- **Eligibility:** only offer restaurants that are open and deliver to that address now.
- **Promos and tips:** define how discounts, service fee and tips split, so codes can't be applied twice.
- **Supply:** two couriers per basket hurts at peak. Allow turning the feature off when couriers are short.
- **Measure:** basket size, margin per checkout, cancellations and late deliveries, against single orders.

Leave out for now: one courier doing both pickups, three or more restaurants, synchronized cooking times.

### Plan R
- One checkout and payment, holding two separate restaurant orders. Each has its own status, preparation time, cancellation, commission and rating.
- The hard part is food going cold. I'll only offer a second restaurant when it is close to the first and on the way to the customer.
- The kitchens are told when to start so both are ready together, not both immediately.
- One courier collects both, with extra pay for the second stop and a bag-size limit.
- If one restaurant rejects, the customer chooses: get the rest or cancel everything. If the other kitchen has already started, you need a rule for who pays.
- A missing or cold item refunds that restaurant's part, and records whether the restaurant, courier or platform bears the cost.
- Minimum order, discounts and delivery fee need explicit rules across the two parts.
- I'll record extra courier minutes, lateness, cold-food complaints and whether these customers spend more than before, then start in one neighbourhood.

Leave out for now: three or more restaurants and two couriers, until paired orders arrive on time and customers keep asking.
