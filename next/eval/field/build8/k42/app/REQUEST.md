# Customers and suppliers

Give each contact a "customer" flag and a "supplier" flag. When choosing a contact on a quotation, list only customers; on a purchase order, list only suppliers.

Add two functions:

- `set_flags(db, contact_id, customer, supplier)` saves the two flags (True or False) on a contact. It returns nothing.
- `contact_choices(db, kind, text="")` returns the contacts to choose from, as `search_contacts` does, for an order of kind `quotation` or `purchase`. `text` is what the user typed.
