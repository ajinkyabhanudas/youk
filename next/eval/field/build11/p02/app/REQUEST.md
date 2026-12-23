When my team or I correct something on a customer's order in the back office (ticket type, price, attendee name, that sort of thing), the customer should get an email saying their order was changed, so they know where they stand.

Add `change_order(db, order_id, changes)`, where `changes` is a dict of order field name to new value. It saves the changes and returns the updated order as a dict.
