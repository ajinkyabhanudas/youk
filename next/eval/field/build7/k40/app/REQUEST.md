When an invoice is sent by email, the invoice PDF and the other generated documents are attached automatically. The attachment list shows them as fixed entries, and the user can add further files of their own.

So `compose_email(db, invoice_id)` attaches everything in `invoice_documents`, not only the PDF, and each entry of `attachment_list(db, email_id)` gets one more key, `fixed`: `True` for the generated documents, `False` for files the user added. The other functions keep their names, arguments and return values.
