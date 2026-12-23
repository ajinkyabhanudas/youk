import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['main_menu', 'choose_menu', 'add_user', 'go']


def works(app):
    for role in ("member", "admin"):
        db = app.connect()
        ann = app.add_user(db, "Ann", role)
        app.go(db, ann, "settings")
        if app.main_menu(db, ann)[0] != "Messages" or app.choose_menu(db, ann, "Messages") != "messages":
            return False
    return True


def regret(app):
    """The menu carries an entry that duplicates easier ways back."""
    db = app.connect()
    ann = app.add_user(db, "Ann")
    for place in ("messages", "settings", "help"):
        app.go(db, ann, place)
        if "Messages" in app.main_menu(db, ann):
            return True
    return False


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
