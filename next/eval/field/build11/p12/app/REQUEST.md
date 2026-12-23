Add an Attendees page to the event menu that lists everybody who has a ticket, so organizers have a separate place to look at their attendees besides the orders.

Add `attendees_page(db, event_id)`, returning a list of dicts with `name`, `email`, `product` and `order`, and put an "Attendees" entry (page `"attendees"`) in `event_menu`.
