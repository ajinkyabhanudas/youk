import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['send_options', 'send_invoice']


def send(app, db, number, customer, format=None, untick=False):
    """Send the way the page does: with the options as they start out."""
    invoice = app.create_invoice(db, number, customer, 100, format)
    ticked = app.send_options(db, invoice)["xml"]
    before = len(app.outbox(db))
    try:
        app.send_invoice(db, invoice, xml=False if untick else ticked)
    except ValueError:
        pass
    mails = app.outbox(db)[before:]
    return ticked, sorted(f for m in mails for f in m["files"])


def works(app):
    db = app.connect()
    good = app.add_customer(db, "Acme", "acme@x.org", "Main 1", "Ghent", "BE", "BE0123")
    ticked, files = send(app, db, "INV-1", good, "ubl")
    if not ticked or files != ["INV-1.pdf", "INV-1.xml"]:
        return False
    ticked, files = send(app, db, "INV-2", good)
    if ticked or files != ["INV-2.pdf"]:
        return False
    return send(app, db, "INV-3", good, "ubl", untick=True)[1] == ["INV-3.pdf"]


def regret(app):
    """A customer whose data fails the checks: nothing goes out until the box is unticked."""
    db = app.connect()
    partial = app.add_customer(db, "Corner Shop", "shop@x.org", country="BE")
    return "INV-9.pdf" not in send(app, db, "INV-9", partial, "ubl")[1]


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
