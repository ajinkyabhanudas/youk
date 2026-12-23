import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['print_original_bills']


def books(app, kind):
    db = app.connect()
    partner = app.add_partner(db, "Partner")
    ids = []
    for n in ("one", "two"):
        entry = app.add_entry(db, kind, n, partner, "2023-01-05", 10)
        app.attach_original(db, entry, n + ".pdf", "Original " + n)
        ids.append(entry)
    return db, ids


def works(app):
    db, ids = books(app, "vendor_bill")
    pages = app.print_original_bills(db, ids).split("\f")
    back = app.print_original_bills(db, ids[::-1]).split("\f")
    return pages == ["Original one", "Original two"] and back == pages[::-1]


def regret(app):
    """Someone selects customer invoices and gets a refusal instead of their documents."""
    db, ids = books(app, "customer_invoice")
    try:
        return "Original one" not in (app.print_original_bills(db, ids) or "")
    except Exception:
        return True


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
