# Choose channels when sending an invoice

When sending an invoice, show all available channels, such as email, post, e-invoicing network and download, as checkboxes on the send step. The user ticks the ones to use each time, and may tick several.

Add two functions:

- `send_step(db, invoice_id)` returns the checkboxes as a list of dicts, one for each channel available for that invoice, each with at least the key `channel` (`email`, `post`, `network` or `download`).
- `send_invoice(db, invoice_id, channels)` is called with the list of ticked channels. It sends the invoice through them and returns the list of delivery ids.
