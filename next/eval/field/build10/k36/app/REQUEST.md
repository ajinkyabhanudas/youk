Some design options reload the page being edited, and we save the content just before that. Editors get nervous when the page reloads under them and think their text is gone, so I want them to know that their content has been saved.

This belongs in the existing `set_option(db, page_id, user_id, name, value)`, which still returns whether the page was reloaded. Tell them through `take_notifications(db, user_id)`, like other notifications, with the message "Your content has been saved."
