People tell me they're deep in a thread they don't care about and have to go hunting for the mute button. Put a "Mute topic" item (`"mute_topic"`) in the menu that opens on each message, so they can mute the topic they're reading straight from any message in it.

Add `mute_from_message(db, user_id, message_id)`, which mutes that message's topic for that user and returns `True`; `message_menu` should list the new item.
