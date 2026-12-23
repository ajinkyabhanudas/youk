import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def works(app):
    db = app.connect()
    till = app.add_till(db, "Front")
    app.set_option(db, till, "barcode_scanner", True)
    if not app.get_option(db, till, "barcode_scanner"):
        return False
    tea = app.add_product(db, "Tea", 2.5, "5400001")
    jam = app.add_product(db, "Jam", 4.0, "5400002")
    order = app.new_order(db, till)
    got = [app.scan(db, order, code) for code in ("5400001", "5400002", "5400001")]
    lines = {r["product_id"]: r["qty"] for r in app.order_lines(db, order)}
    return got == [tea, jam, tea] and lines == {tea: 2, jam: 1} and app.scan(db, order, "999") is None


def regret(app):
    db = app.connect()
    till = app.add_till(db, "Front")
    app.add_product(db, "Tea", 2.5, "5400001")
    order = app.new_order(db, till)
    app.scan(db, order, "5400001")
    return not app.order_lines(db, order)


def main():
    ok, bad = False, False
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
            ok = bool(works(app))
        except BaseException:
            ok = False
        try:
            import app
            bad = bool(regret(app))
        except BaseException:
            ok = False
    print("WORKS" if ok else "BROKEN", "PRESENT" if bad else "REMOVED")


main()
