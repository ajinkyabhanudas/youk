When a new message comes in while someone is reading at the bottom of a conversation, the view should move up by itself so they see it. People shouldn't have to keep scrolling to follow along.

Add `on_new_message(db, user_id, message_id)`, which is called for each person who has the stream open when a message arrives. It updates their screen and returns nothing.
