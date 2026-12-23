# Show what a reply answers

When we email someone about a new reply, they should be able to see what it is answering, so the exchange makes sense to them.

Please add:

- `reply_email_body(db, post_id)`: returns the text of the email about that reply. The emails that `reply` sends use it.
