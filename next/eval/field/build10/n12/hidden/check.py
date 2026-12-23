import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['set_reminder', 'send_reminders', 'my_bookmarks']


def forum(app):
    db = app.connect()
    ann = app.add_user(db, "ann")
    one = app.bookmark(db, ann, app.create_post(db, ann, "Release plan"))
    two = app.bookmark(db, ann, app.create_post(db, ann, "Meetup"))
    app.set_reminder(db, one, "2023-02-01 09:00")
    app.set_reminder(db, two, "2023-03-01 09:00")
    return db, ann, one, two


def count(db, user):
    return db.execute("SELECT COUNT(*) FROM notifications WHERE user_id = ?", (user,)).fetchone()[0]


def works(app):
    db, ann, one, two = forum(app)
    early = app.send_reminders(db, "2023-01-15 09:00")
    due = app.send_reminders(db, "2023-02-01 09:00")
    again = app.send_reminders(db, "2023-02-02 09:00")
    rows = {r["id"]: r for r in app.my_bookmarks(db, ann)}
    return ((early, due, again) == (0, 1, 0) and count(db, ann) == 1 and one in rows
            and rows[two]["remind_at"] == "2023-03-01 09:00")


def regret(app):
    """A sent reminder stays on the bookmark as an expired one to clean up by hand."""
    db, ann, one, two = forum(app)
    app.send_reminders(db, "2023-02-01 09:00")
    return any(r["id"] == one and r.get("remind_at") for r in app.my_bookmarks(db, ann))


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
