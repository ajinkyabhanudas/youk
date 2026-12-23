People can send a message to any conversation from wherever they are. When it goes to a conversation other than the one on screen, take them straight to that conversation so they see their message in its context.

Add `send_from_screen(db, user_id, channel, topic, body)`. It sends the message and returns the `(channel, topic)` on screen afterwards.
