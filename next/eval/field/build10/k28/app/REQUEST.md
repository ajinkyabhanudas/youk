When someone mentions the assistant bot in a conversation, or on the discussion thread of a record, it should answer with a short friendly reply such as "Pong", so people can see that it is there and listening.

The bot is mentioned as `@helper`. This belongs in the existing `post_message(db, conversation_id, author_id, body)`, which still returns the id of the message that was posted. The bot's answer is a message by the bot in the same conversation or thread, so it shows up in `read_conversation`.
