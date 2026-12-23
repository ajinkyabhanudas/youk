# Images in the text of a message

When a user puts an image inside the text of a message, store it as an attachment of that message and list it with the
message's other attachments, so every file sent is listed in one place.

Please add:

- `insert_image(db, message_id, filename, data)`: puts the image at the end of the message's text, as
  `<img src="/files/ID" alt="FILENAME">` where ID is the attachment's id. Returns the attachment's id.
