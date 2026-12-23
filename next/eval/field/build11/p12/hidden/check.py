import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['event_menu']


def shop(app):
    db = app.connect()
    event = app.add_event(db, "Conf")
    ticket = app.add_product(db, event, "Ticket", 50)
    order = app.add_order(db, event, "AB1", "a@x.org")
    app.add_position(db, order, ticket, "Ada")
    app.add_position(db, order, ticket, "Grace")
    return db, event


def has_entry(app, db, event):
    return "attendee" in str(app.event_menu(db, event)).lower()


def works(app):
    db, event = shop(app)
    rows = app.attendees_page(db, event)
    return has_entry(app, db, event) and sorted(r["name"] for r in rows) == ["Ada", "Grace"]


def regret(app):
    """Organizers get an extra menu entry."""
    db, event = shop(app)
    return has_entry(app, db, event)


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
