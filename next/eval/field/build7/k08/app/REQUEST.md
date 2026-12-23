Show staff a What's New notification in the admin area for the entries in our product changelog that they have not seen yet, so everyone hears about what we have released.

Please add two functions:

- `whats_new(db, staff_id, now)` returns the entries to notify this staff member about, newest first, as a list of dicts in the same form as `changelog(db)`. The admin area calls it right after `visit_admin`.
- `mark_whats_new_seen(db, staff_id, now)` is called when they close the notification; those entries are then seen. It returns nothing.
