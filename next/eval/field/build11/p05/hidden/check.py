import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = []


def setup(app):
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    message = app.send_message(db, ann, "dev", "build", "red again")
    return db, ann, bob, message


def listed(app, db, user, message):
    return "mute_topic" in str(app.message_menu(db, user, message)).lower()


def works(app):
    db, ann, bob, message = setup(app)
    app.send_message(db, ann, "dev", "lunch", "noon?")
    offered = listed(app, db, bob, message)
    app.mute_from_message(db, bob, message)
    return (offered and app.is_muted(db, bob, "dev", "build") and not app.is_muted(db, bob, "dev", "lunch")
            and not app.is_muted(db, ann, "dev", "build") and "reply" in str(app.message_menu(db, bob, message)))


def regret(app):
    """The message menu carries a topic action."""
    db, ann, bob, message = setup(app)
    menu = str(app.message_menu(db, bob, message)).lower() + str(app.message_menu(db, ann, message)).lower()
    return "mute" in menu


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
