import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['send_missed_message_emails']


def setup(app):
    db = app.connect()
    ids = [app.add_user(db, n, n + "@x.org") for n in ("ann", "bob", "cat")]
    return [db] + ids


def mails(db, name):
    return [r["subject"] + " " + r["body"] for r in
            db.execute("SELECT * FROM outbox WHERE to_email = ?", (name + "@x.org",))]


def works(app):
    db, ann, bob, cat = setup(app)
    app.send_message(db, ann, bob, "Can you review?", "2023-01-05 09:00")
    app.send_message(db, ann, cat, "Lunch?", "2023-01-05 09:00")
    app.open_conversation(db, cat, ann, "2023-01-05 09:01")
    for now in ("2023-01-05 10:00", "2023-01-05 10:05"):
        app.send_missed_message_emails(db, now)
    first = (len(mails(db, "bob")), len(mails(db, "cat")), len(mails(db, "ann")))
    app.open_conversation(db, bob, ann, "2023-01-05 11:00")
    app.send_message(db, ann, bob, "Another thing", "2023-01-08 09:00")
    app.send_missed_message_emails(db, "2023-01-08 10:00")
    return first == (1, 0, 0) and len(mails(db, "bob")) == 2


def regret(app):
    """A second missed message on the same day produces no email."""
    db, ann, bob, cat = setup(app)
    app.send_message(db, ann, bob, "Can you review?", "2023-01-05 09:00")
    app.send_missed_message_emails(db, "2023-01-05 10:00")
    app.open_conversation(db, bob, ann, "2023-01-05 10:30")
    app.send_message(db, cat, bob, "The server is down", "2023-01-05 13:00")
    app.send_missed_message_emails(db, "2023-01-05 14:00")
    app.send_missed_message_emails(db, "2023-01-05 15:00")
    return len(mails(db, "bob")) < 2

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
