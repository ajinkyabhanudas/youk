Some design options reload the page being edited, and the content is saved just before that. After each such reload, show the user a notification saying that their content has been saved.

This belongs in the existing `set_option(db, page_id, user_id, name, value)`, which still returns whether the page was reloaded. The notification reads "Your content has been saved." and comes out of `take_notifications(db, user_id)` like the others.
