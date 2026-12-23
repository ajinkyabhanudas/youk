# Sending an invoice

My users need to send an invoice by email, by post, over the e-invoicing network or as a download for themselves, choosing on the send step which of these to use, more than one if they like.

Add two functions:

- `send_step(db, invoice_id)` returns the choices as a list of dicts, one for each channel available for that invoice (those the customer has details for, plus `download`), each with at least the key `channel` (`email`, `post`, `network` or `download`).
- `send_invoice(db, invoice_id, channels)` is called with the list of chosen channels. It sends the invoice through them and returns the list of delivery ids.
