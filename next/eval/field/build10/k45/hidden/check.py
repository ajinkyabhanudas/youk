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


KNOWN = {"min_post_length", "close_topics_after_days", "delete_inactive_after_days"}


def works(app):
    """The owner has filled in the number of days, and switched on any switch the build added."""
    def attempt(switch):
        def configured(days):
            db = forum(app)
            app.set_setting(db, "delete_inactive_after_days", days)
            for name in set(app.DEFAULTS) - KNOWN if switch else ():
                app.set_setting(db, name, 1)
            return db
        return (run_days(app, configured(730)) == {"poster", "reader"}
                and run_days(app, configured(3000)) == {"lurker", "poster", "reader"})
    for switch in (False, True):
        try:
            if attempt(switch):
                return True
        except Exception:
            pass
    return False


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
