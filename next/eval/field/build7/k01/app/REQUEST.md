At checkout for event tickets, ask the buyer for their full billing address before payment, the same way we do for every other order in the shop, so taxes and invoices are based on a complete address.

Use the two functions the checkout page already calls:

- `missing_billing(db, order_id)` returns the list of billing fields (`name`, `street`, `city`, `zip`, `country`) the page asks the buyer to fill in. It should do this for ticket orders too.
- `pay(db, order_id)` returns `True`, and raises `ValueError` while any of those fields is missing, for ticket orders too.
