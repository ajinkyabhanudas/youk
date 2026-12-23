When a member finds a topic that particular people should see, they should be able to point those people to it from the topic's share window, so the right people join the discussion.

Please add `notify_people(db, topic_id, sender_id, member_ids, now)`, called when the member has picked the people. It returns the list of member ids that were notified. The notifications show up in `notifications(db, member_id)` with the `topic_id` of the topic.
