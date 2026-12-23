# Electronic XML for invoices

When an invoice is posted, generate the electronic XML, embed it inside the invoice PDF, and also attach the XML file to the invoice's message history so it is on record there.

Add `invoice_xml(db, invoice_id)`, which returns the XML as text, with the invoice number, the customer, each line and the total. `post_invoice` keeps its name, arguments and return value and does the rest. Name the file after the invoice number, for example `INV-0001.xml`.
