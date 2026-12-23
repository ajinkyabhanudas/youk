When our issue tracker posts an update into chat, @-mention the people named in the issue, such as the assignee, so they see that it concerns them.

Add `post_issue_update(db, event)`, which posts to the tracker's stream and returns the message id. `event` is a dict with `key`, `title`, `action` (`"opened"`, `"assigned"`, `"commented"` or `"status_changed"`), `actor` (tracker login), `assignee` (tracker login or `None`) and `detail` (text).
