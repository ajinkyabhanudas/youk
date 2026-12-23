When someone filters to one conversation, they should be able to select a message there and see a marker on it, a second marker alongside the one for their place in the main list, which stays where it was.

Add `select_in_filtered(db, user_id, message_id)`, which returns nothing, and have `filtered_list` show both markers in `markers`: "selected" on the message selected there, "place" on their place in the main list.
