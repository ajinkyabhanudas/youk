People mentioning a channel or a user group often know what it is for but not what it is called, so while they type the mention, suggest matches: typing its name, or a word from its description, should get them there.

The function is `suggest_mentions(db, user_id, typed)`: `user_id` is the person typing and `typed` is the text so far, without any sigil. It returns a list of dicts `{"kind": "channel" or "group", "name": ...}`, best match first, covering only channels that person can see.
