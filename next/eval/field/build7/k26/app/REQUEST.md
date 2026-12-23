# Barcode scanners at the till

Support barcode scanners at the till. Add a "barcode scanner" option to the till's settings; when it is enabled, load the barcode rules so that scanning a product adds it to the order.

The option's key is `barcode_scanner`, used with `get_option` and `set_option`. Add `scan(db, order_id, code)`, which is called with whatever a scanner reads while an order is open. It returns the id of the product it added to the order, or `None` if it added none; a scan that is not handled as a barcode goes to the search field like typed text.
