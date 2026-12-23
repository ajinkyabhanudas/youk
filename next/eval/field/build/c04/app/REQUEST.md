# Let shoppers update their cart

Let shoppers update their cart, changing quantities and adding products, all with one "Update cart" button.

Add to `app.py`:

`update_cart(db, order_id, lines)` saves the submitted cart page and returns the new order total in cents.
`lines` is a list of dicts with the keys `id`, `variant_id` and `quantity`, as sent by the shopper's
browser. A dict with an `id` is a line already in the cart (`variant_id` may be left out); one without an
`id` is a product being added. Raise `ValueError` for a request that can't be accepted.
