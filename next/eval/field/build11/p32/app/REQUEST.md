Our organisation admins should be able to remove other people from channels, for example when someone has moved to another team and shouldn't be in there any more.

Add `remove_from_channel(db, acting_user_id, channel_id, user_id)`. It returns True if the person was removed and False if the acting user is not allowed to do it.
