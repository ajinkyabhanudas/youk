# Type the country in an address

In the country field of an address, let the user type a name. If no country with that name exists yet, create it on the spot and use it, as we do for other selection fields.

Add `set_country(db, address_id, text)`. `text` is what the user typed. It saves the country on the address and returns the country's id.
