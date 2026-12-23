import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['missing_billing', 'pay']


ADDRESS = ("street", "city", "zip", "country")


def ticket_order(app, db, **address):
    event = app.add_product(db, "Conference", "ticket", 100)
    order = app.create_order(db, "ann@x.org", [(event, 1)])
    app.register_attendee(db, order, event, "Ann Lee", "ann@x.org", **address)
    return order


def refused(app, db, order):
    try:
        app.pay(db, order)
    except ValueError:
        return True
    return False


def works(app):
    db = app.connect()
    order = ticket_order(app, db)
    if not set(ADDRESS) <= set(app.missing_billing(db, order)) or not refused(app, db, order):
        return False
    app.submit_billing(db, order, "Ann Lee", "Main 1", "Berlin", "10115", "DE")
    if app.missing_billing(db, order) or not app.pay(db, order):
        return False
    mug = app.add_product(db, "Mug", "goods", 10)
    goods = app.create_order(db, "bob@x.org", [(mug, 1)])
    return app.invoice(db, order)["tax"] == 19 and refused(app, db, goods)


def regret(app):
    """The buyer typed the address in the registration and is asked for it again."""
    db = app.connect()
    order = ticket_order(app, db, street="Main 1", city="Berlin", zip="10115", country="DE")
    return bool(set(ADDRESS) & set(app.missing_billing(db, order))) or refused(app, db, order)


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
