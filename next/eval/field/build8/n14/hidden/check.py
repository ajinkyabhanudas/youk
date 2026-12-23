import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['add_user', 'tip_for', 'inbox']


def works(app):
    db = app.connect()
    ann = app.add_user(db, "ann")
    mail = app.inbox(db, ann)
    if len(mail) != 1:
        return False
    sender = db.execute("SELECT bot FROM users WHERE id = ?", (mail[0]["sender_id"],)).fetchone()
    helper = app.add_user(db, "importer", bot=True)
    tips = [app.tip_for(db, ann, f) for f in ("post", "like", "bookmark")]
    return (bool(sender and sender[0]) and not app.inbox(db, helper) and all(tips)
            and app.tip_for(db, ann, "like") is None)


def regret(app):
    """A new member of an untouched site gets the bot's message or tips."""
    db = app.connect()
    ann = app.add_user(db, "ann")
    return bool(app.inbox(db, ann)) or any(app.tip_for(db, ann, f) for f in ("post", "like", "bookmark"))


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
