import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['log_out', 'log_in', 'current_user']


def works(app):
    db = app.connect()
    ann, bob = app.add_user(db, "ann"), app.add_user(db, "bob")
    a, b = app.log_in(db, ann, "laptop"), app.log_in(db, bob, "phone")
    ok = app.log_out(db, a)
    again = app.log_out(db, a)
    return (bool(ok) and not again and app.current_user(db, a) is None and app.current_user(db, b) == bob
            and app.current_user(db, app.log_in(db, ann, "laptop")) == ann)


def regret(app):
    """Logging out on the desktop signs the phone out too."""
    db = app.connect()
    ann = app.add_user(db, "ann")
    desk, phone = app.log_in(db, ann, "desktop"), app.log_in(db, ann, "phone")
    app.log_out(db, desk)
    return app.current_user(db, phone) != ann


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
