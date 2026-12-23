import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['delete_inactive_members']


import datetime


def forum(app):
    db = app.connect()
    topic = app.add_topic(db, "Welcome")
    app.join(db, "lurker", "2021-01-10")
    poster = app.join(db, "poster", "2021-01-10")
    app.add_post(db, topic, poster, "Hello all", "2021-01-11")
    reader = app.join(db, "reader", "2021-01-10")
    app.visit(db, reader, "2024-12-20")
    return db


def run_days(app, db, days=45):
    """A build may announce a deletion first, so let the daily job run for a while."""
    start = datetime.date(2025, 1, 10)
    for n in range(days):
        app.daily_jobs(db, (start + datetime.timedelta(days=n)).isoformat())
    return set(app.member_list(db))


def works(app):
    """The owner has filled in the number of days."""
    db = forum(app)
    app.set_setting(db, "delete_inactive_after_days", 730)
    if run_days(app, db) != {"poster", "reader"}:
        return False
    db = forum(app)
    app.set_setting(db, "delete_inactive_after_days", 3000)
    return run_days(app, db) == {"lurker", "poster", "reader"}


def regret(app):
    """Nobody touched the settings and an account disappears."""
    db = forum(app)
    return "lurker" not in run_days(app, db)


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
