I want my staff to keep up with what we release, so the admin area should show them a What's New from our product changelog with the entries they haven't seen yet, until they close it.

Please add two functions:

- `whats_new(db, staff_id, now)` returns the entries to show this staff member, newest first, as a list of dicts in the same form as `changelog(db)`. The admin area calls it right after `visit_admin`.
- `mark_whats_new_seen(db, staff_id, now)` is called when they close it; those entries are then seen. It returns nothing.
