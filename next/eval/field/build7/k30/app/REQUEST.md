# Readable event addresses

Build each event's web address from its name plus its start and end dates, for example "spring-fair-2021-04-10-to-2021-04-12", and include the dates in the event's default display name too.

Change the two existing functions and keep their arguments: `event_address(db, event_id)` returns the address as in the example, and `display_name(db, event_id)` returns the default name with both dates, for example `Spring Fair (2021-04-10 to 2021-04-12)`. `open_page(db, address)` must open the event at its address.
