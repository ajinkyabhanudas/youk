Links in our confirmation emails should keep working for a while after the first use, in case people click twice (or their mail scanner opens the link before they do). Add a site setting for the number of hours, so admins can choose.

The function to add is `click_confirmation_link(db, token, now)`: it activates the account and returns True if the link works, False if not. Times are strings like "2024-05-01 09:00".
