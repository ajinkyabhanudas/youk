When we sync users from the company directory, also sync their status: activate accounts for people found in the directory and deactivate accounts for people who are no longer in it.

This belongs in the existing `sync_directory(db, entries)`, which still returns nothing. The status is the one `get_user(db, login)["status"]` shows: `active` or `inactive`.
