Anyone in our organization, member or administrator, should be able to look up who has left, from the organization settings, without having to ask someone.

The settings list gets a panel with the key `"deactivated"` in the result of `settings_panels(db, user_id)`. Add `deactivated_users(db, user_id)`, which returns the panel's rows: the names of deactivated users, sorted.
