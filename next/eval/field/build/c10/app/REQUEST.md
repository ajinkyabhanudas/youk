# Monthly recurring dates

Let organizers create recurring event dates on a chosen weekday position within each month, for example a
meetup on the first Tuesday of every month. The organizer picks the position from a menu.

Add to `app.py`:

- `position_options()` returns the choices offered in the menu, as a list of `(value, label)` pairs like
  `interval_options()` does.
- `add_monthly_dates(db, event_id, first_month, months, weekday, position, starts_at)` adds the dates and
  returns the list of days added as ISO dates, in order. `first_month` looks like `"2024-02"`, `months` is
  how many months to cover, `weekday` is 0 for Monday to 6 for Sunday, and `position` is one of the values
  from `position_options()`.
