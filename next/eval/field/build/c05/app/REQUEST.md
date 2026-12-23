# Taxes that are included in the price

Support tax rates that are included in product prices, such as VAT, alongside the taxes added at checkout
that we have now. Our German shoppers expect the price they see to be the price they pay, with the VAT
shown on the receipt.

Add to `app.py`:

- `add_included_tax_rate(db, zone_id, name, percent)` saves such a rate for a zone and returns its id.
- `order_summary(db, order_id)` returns a dict, all in cents: `included_tax` (tax contained in the prices
  charged), `added_tax` (tax added at checkout) and `total` (what the customer pays).
