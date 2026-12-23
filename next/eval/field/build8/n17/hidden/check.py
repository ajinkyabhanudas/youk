import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['preferences_page', 'set_preference', 'post_history']


def forum(app):
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    post = app.create_post(db, ann, "one")
    app.edit_post(db, post, "two")
    return db, ann, bob, post


def works(app):
    db, ann, bob, post = forum(app)
    other = app.create_post(db, bob, "a")
    app.edit_post(db, other, "b")
    app.set_preference(db, ann, "public_edit_history", True)
    return app.post_history(db, bob, post) == ["one"] and app.post_history(db, ann, other) is None


def regret(app):
    """In a community that keeps history private, members are still offered a personal opt-in."""
    db, ann, bob, post = forum(app)
    app.set_site_setting(db, "history_public", False)
    return "public_edit_history" in app.preferences_page(db, bob)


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
