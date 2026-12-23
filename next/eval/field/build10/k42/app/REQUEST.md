# Customers and suppliers

Our contacts mix customers and suppliers, so I want to mark which is which: whoever makes a quotation should get our customers to choose from, and whoever makes a purchase order our suppliers, without wading through the others.

Add two functions:

- `set_flags(db, contact_id, customer, supplier)` saves whether a contact is a customer and whether it is a supplier (True or False). It returns nothing.
- `contact_choices(db, kind, text="")` returns the contacts to choose from for an order of kind `quotation` or `purchase`, in the order they are offered, as a list like the one `search_contacts` returns. `text` is what the user typed.
