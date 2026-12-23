When someone comes back to a big backlog (more than 100 unread), open a dialog that tells them how many unread messages they have and offers to mark them all read; they can accept or carry on reading where they left off. It saves people from feeling buried.

Add `return_dialog(db, user_id)`, returning None when no dialog is needed, otherwise a dict with `unread` (the number) and `text`; and `mark_all_read(db, user_id)`.
