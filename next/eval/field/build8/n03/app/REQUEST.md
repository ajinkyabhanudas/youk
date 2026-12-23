The organization settings list the panels a person can open. Show the panel of deactivated users in that list for all members as well as administrators, so everybody can look up who has left.

The panel's key is `"deactivated"` in the result of `settings_panels(db, user_id)`. Add `deactivated_users(db, user_id)`, which returns the panel's rows: the names of deactivated users, sorted.
