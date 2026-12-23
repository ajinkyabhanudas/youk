# Welcome in the account menu

Add a Welcome entry to the account menu at the top left, next to settings and sign out, that takes the signed-in user to the welcome page.

`account_menu(db, session_id)` and `click_menu(db, session_id, entry)` keep their names and arguments. The new entry is called `Welcome`, and `click_menu(db, session_id, "Welcome")` returns the page that opens, as it does for the others.
