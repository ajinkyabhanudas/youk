Our code hosting tool should report merge requests in chat: post each notification into a topic named with the merge request's number and its title, so people can see what each topic is about.

Add `handle_merge_request(db, channel_id, event)`, where `event` is `{"number": int, "title": str, "action": "opened" | "updated" | "commented" | "merged", "user": str}`. It posts one message in the channel and returns the message id.
