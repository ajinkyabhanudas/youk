# Site title in email subjects

Start the subject of every email the forum sends with the site's title in square brackets, for example
"[Acme Community] New reply to your topic", so members can tell where the email comes from.

Please add:

- `email_subject(db, text)`: returns the full subject for an email whose own subject is `text`. Every email the forum
  sends uses it.
