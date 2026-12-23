# Accounting entry for payments

When a payment is registered on an invoice, create its accounting entry automatically on the outstanding payments
account of the payment method, falling back to the company's default account if the payment method has none. The entry
is later matched with the bank transaction.

`register_payment` keeps its arguments and return value. The entry goes in the `entries` table like the others, with
the payment's id in `payment_id`: debit the outstanding account, credit the customer's receivable.

Please add:

- `payment_entry(db, payment_id)`: returns a dict with `account` and `amount` for the entry on the outstanding account,
  or `None` if the payment has no entry.
- `match_bank_line(db, line_id, payment_id)`: links the bank line to the payment (`bank_lines.payment_id`) and moves the
  amount from the outstanding account to the company's bank account. Returns `True`.
