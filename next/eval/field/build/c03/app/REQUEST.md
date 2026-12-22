# Subscriptions with a start date in the past

Let organizations create subscriptions with a start date in the past, including reusing an external ID from
a terminated one. Customers often begin using the product before anyone enters the subscription, and the
invoices should cover that time too.

Add to `app.py`:

`subscribe_from(db, customer_id, external_id, plan_code, start_date)` creates the subscription and returns
its id. `start_date` is an ISO date such as `"2024-01-01"`. Invoices keep being made with
`bill_subscription`. Raise `ValueError` for a request that can't be accepted.
