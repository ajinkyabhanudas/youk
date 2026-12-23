In the send-invoice step, offer to generate the electronic XML version alongside the PDF. If the format is enabled for the invoice, tick that option by default, and run the format's validation checks when generating.

- Add `send_options(db, invoice_id)`, which returns `{"pdf": True, "xml": True or False}`: the options of the step and whether each starts ticked.
- Extend `send_invoice(db, invoice_id, xml)`, where `xml` says whether the XML option is ticked. It returns `{"files": [...], "errors": [...]}` as now, and the XML file is called `<number>.xml`.
