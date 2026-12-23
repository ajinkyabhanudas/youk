# Show what a reply answers

When we email someone about a new reply, put the reply first and then add an "In reply to" section containing the
earlier post it answers, so the email holds both sides of the exchange.

Please add:

- `reply_email_body(db, post_id)`: returns the text of the email about that reply. The emails that `reply` sends use it.
