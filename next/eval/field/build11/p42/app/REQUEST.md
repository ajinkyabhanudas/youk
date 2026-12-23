I want to be able to turn off reposts from one particular person I follow without unfollowing them. I like what they write, I just don't want to see their reposts.

Add `set_reposts_hidden(db, user_id, target_id, hidden)`, where `hidden` is True to turn their reposts off for me and False to turn them back on.
