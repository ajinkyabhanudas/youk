import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['filter_form', 'check_all', 'add_user', 'create_channel']


def team(app):
    db = app.connect()
    ann, bob = app.add_user(db, "Ann Dev"), app.add_user(db, "Bob")
    dev = app.create_channel(db, "devops", [bob])
    app.create_channel(db, "lunch", [ann])
    return db, ann, bob, dev


def works(app):
    db, ann, bob, dev = team(app)
    shown, ticked = app.filter_form(db, "dev"), app.check_all(db, "dev")
    return all(list(x["users"]) == [ann] and list(x["channels"]) == [dev] for x in (shown, ticked))


def regret(app):
    """Someone ticking users with "check all" also selects channels to copy."""
    db, ann, bob, dev = team(app)
    return bool(app.check_all(db, "")["channels"])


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
