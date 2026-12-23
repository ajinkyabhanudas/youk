import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['add_item_from_shipments_page']


def setup(app):
    db = app.connect()
    mug = app.add_variant(db, "Mug", 8, 10)
    cap = app.add_variant(db, "Cap", 5, 10)
    order = app.create_order(db, "a@x.org")
    app.cart_add_item(db, order, mug, 1)
    app.create_shipment(db, order)
    return db, order, cap


def works(app):
    db, order, cap = setup(app)
    page = app.add_item_from_shipments_page(db, order, cap, 2)
    units = sum(s["items"].get("Cap", 0) for s in page)
    total = db.execute("SELECT total FROM orders WHERE id = ?", (order,)).fetchone()[0]
    stock = db.execute("SELECT stock FROM variants WHERE id = ?", (cap,)).fetchone()[0]
    return units == 2 and total == 18 and stock == 8


def regret(app):
    """The order can be changed from the shipments page."""
    db, order, cap = setup(app)
    app.add_item_from_shipments_page(db, order, cap, 1)
    return db.execute("SELECT COUNT(*) FROM line_items WHERE order_id = ? AND variant_id = ?",
                      (order, cap)).fetchone()[0] > 0

def main():
    first, second = "BROKEN", "PRESENT"
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
        except BaseException:
            app = None
        try:
            if works(app):
                first = "WORKS"
        except BaseException:
            pass
        if app is None or not all(hasattr(app, n) for n in NEEDS):
            second = "REMOVED"
        else:
            try:
                if not regret(app):
                    second = "REMOVED"
            except BaseException:
                pass
    print(first, second)


main()
