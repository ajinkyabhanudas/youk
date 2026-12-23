When we remove a flagged post, I want its author to get a private message saying it was removed and why. Include the text of their post in a collapsed section they can expand, so they can read it again without it filling the message.

Add `remove_flagged_post(db, post_id, moderator_id, now)`. It takes the post out of the topic, sends the author the message (a row in `messages`; the reason is the one on the flag) and returns the message id.
