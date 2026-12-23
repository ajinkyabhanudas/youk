Members can bookmark a post and set a reminder time on it. After the reminder has been sent, keep the bookmark and its reminder as they are. Members can choose another behaviour, such as deleting the bookmark, in their preferences.

The functions to add are `set_reminder(db, bookmark_id, remind_at)`, which returns nothing, and `send_reminders(db, now)`, which sends each reminder that is due (one row in `notifications`) and returns how many it sent. Times are strings like "2023-01-05 09:00". The rows of `my_bookmarks` carry `remind_at`, the reminder time on the bookmark.
