import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['field_shakes']


def setup(app):
    db = app.connect()
    app.add_user(db, "Alice Moore", "alice@x.org")
    app.add_user(db, "Bob Stone", "bob@x.org")
    return db


def works(app):
    db = setup(app)
    good = [("Alice Moore", "enter"), ("bob@x.org", "comma"), ("Alice Moore", "paste"),
            ("Alice Moore, Bob Stone", "paste")]
    return (all(not app.field_shakes(db, t, h) for t, h in good)
            and bool(app.field_shakes(db, "Zed Nobody", "enter"))
            and bool(app.field_shakes(db, "qqqq", "comma")))


def regret(app):
    """Pasting part of a name, which the suggestions can finish, is treated as a mistake."""
    db = setup(app)
    return any(app.field_shakes(db, t, "paste") for t in ("Ali", "Sto", "Alice Mo"))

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
