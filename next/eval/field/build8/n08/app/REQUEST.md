Send mobile push notifications for direct messages and mentions when the user is away. If they are currently active on their computer, skip the push. New accounts start with this behaviour, and a setting lets users get pushes at all times.

Sending goes through `send_message(db, sender_id, body, now, recipient_id=None, channel=None)`, as now, and returns the message id. Each push is a row in `pushes` (user_id, message_id). The setting is changed with `set_push_when_active(db, user_id, on)`, which returns nothing.
