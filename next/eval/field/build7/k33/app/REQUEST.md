The "print original bills" action merges the original documents of the selected entries into one PDF. It applies to vendor bills: if the selection contains customer invoices, refuse with a message saying only vendor bills can be printed.

Add `print_original_bills(db, entry_ids)`. It returns the merged PDF content (use `merge_pdfs`), with the documents in the order of the selection. To refuse, raise `ValueError` with the message.
