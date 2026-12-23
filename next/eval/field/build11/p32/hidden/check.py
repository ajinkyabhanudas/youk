import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['remove_from_channel']


def setup(app, private, admin_inside):
    db = app.connect()
    root = app.add_user(db, "root", True)
    ann, bob = app.add_user(db, "ann"), app.add_user(db, "bob")
    ch = app.create_channel(db, ann, "c", private=private)
    app.add_to_channel(db, ann, ch, bob)
    if admin_inside:
        app.add_to_channel(db, ann, ch, root)
    return db, root, ann, bob, ch


def works(app):
    for private, inside in ((False, False), (False, True), (True, True)):
        db, root, ann, bob, ch = setup(app, private, inside)
        if app.remove_from_channel(db, ann, ch, bob) or not app.is_member(db, ch, bob):
            return False
        if not app.remove_from_channel(db, root, ch, bob) or app.is_member(db, ch, bob):
            return False
        if not app.is_member(db, ch, ann):
            return False
    return True


def regret(app):
    """A private channel with no admin in it cannot be managed."""
    db, root, ann, bob, ch = setup(app, True, False)
    app.remove_from_channel(db, root, ch, bob)
    return app.is_member(db, ch, bob)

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
