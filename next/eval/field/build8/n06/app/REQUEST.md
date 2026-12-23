While someone types a mention of a channel or a user group, suggest matches as they type. Match the typed text against both the name and the description of each channel and group.

The function is `suggest_mentions(db, user_id, typed)`: `user_id` is the person typing and `typed` is the text so far, without any sigil. It returns a list of dicts `{"kind": "channel" or "group", "name": ...}`, best match first.
