Let our store staff add products to an order directly on the shipments page in the admin, so they do not have to go back to the cart page.

Add `add_item_from_shipments_page(db, order_id, variant_id, quantity)`. It adds the product to the order and its shipments and returns `shipments_page(db, order_id)`.
