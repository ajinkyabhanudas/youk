Let everyone in the organization, including ordinary members and guests, open all the organization settings tabs. People who are not administrators see the values read-only, so it is transparent how the organization is set up.

The functions are the ones there now: `settings_menu(db, user_id)` returns the list of tab names shown to the user, and `open_tab(db, user_id, tab)` returns `{"values": {...}, "editable": True or False}`.
