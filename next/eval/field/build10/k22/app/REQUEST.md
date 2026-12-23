# Electronic XML for invoices

When I post an invoice I want its electronic XML made too and carried inside the invoice PDF, so my customers' software can read it and we have it on record with the invoice.

Add `invoice_xml(db, invoice_id)`, which returns the XML as text, with the invoice number, the customer, each line and the total. `post_invoice` keeps its name, arguments and return value and does the rest. Name the file after the invoice number, for example `INV-0001.xml`.
