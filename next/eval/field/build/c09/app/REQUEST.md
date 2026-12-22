# Export invoice lines to CSV

Export invoice line items to CSV with the date range each fee covers, in the customer's timezone. Our
customers' finance teams load it into their own spreadsheets.

Add to `app.py`:

`export_invoice_csv(db, invoice_id)` returns the CSV as a string: a header row
`description,amount,from_date,to_date`, then one row per fee in the order they were added. `amount` is in
cents. The dates look like `2024-01-31` and are the days in the customer's timezone.
