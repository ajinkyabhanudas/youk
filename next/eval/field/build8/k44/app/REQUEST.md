In the share window of a topic, add a 'notify' option: the member picks one or more people, and each of them gets a notification pointing to the topic.

Please add `notify_people(db, topic_id, sender_id, member_ids, now)`, called when the member has picked the people. It returns the list of member ids that were notified. The notifications show up in `notifications(db, member_id)` with the `topic_id` of the topic.
