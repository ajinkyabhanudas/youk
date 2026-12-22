# Show availability in the event calendar

Show in the event calendar whether each date is available, sold out, or offers a waiting list, so visitors
don't have to click through every date.

Add to `app.py`:

`event_calendar(db, event_id)` returns a list with one dict per date, in date order, with the keys `day`
and `status`. `status` is `"available"`, `"sold out"` or `"waiting list"`.
