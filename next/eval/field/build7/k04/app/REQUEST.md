Let a chat channel follow a record in the same way a person can. Whenever something is posted on that record, the message is also delivered to the channel, so its members see it there.

Please add `follow_with_channel(db, record_id, channel_id)`, which makes the channel a follower of the record and returns nothing. From then on `post_on_record` also delivers the message to the channel, where `channel_messages(db, channel_id)` shows it with the text that was posted.
