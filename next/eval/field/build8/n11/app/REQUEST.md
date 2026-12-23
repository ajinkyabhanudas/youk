When someone clicks a channel in the sidebar while they are somewhere else, take them to the latest topic in that channel. If they are already in the channel, a click shows all its topics together.

Add `click_channel(db, user_id, channel_id)`: it changes the person's view and returns it as `{"channel": id, "topic": name or None}`.
