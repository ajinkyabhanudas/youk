import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['send_message', 'register_device']


def team(app):
    db = app.connect()
    ids = [app.add_user(db, n) for n in ("ann", "bob", "cat")]
    for i in ids:
        app.register_device(db, i, "phone-%d" % i)
    return [db] + ids


def pushed(db, message):
    return sorted(r[0] for r in db.execute("SELECT user_id FROM pushes WHERE message_id = ?", (message,)))


def works(app):
    db, ann, bob, cat = team(app)
    app.heartbeat(db, cat, 1000)
    direct = app.send_message(db, ann, "lunch?", 9000, recipient_id=bob)
    mention = app.send_message(db, ann, "@cat please look", 9000, channel="dev")
    plain = app.send_message(db, ann, "morning all", 9000, channel="dev")
    return pushed(db, direct) == [bob] and pushed(db, mention) == [cat] and pushed(db, plain) == []


def regret(app):
    """A new user tries notifications while sitting at the computer and nothing arrives."""
    db, ann, bob, cat = team(app)
    app.heartbeat(db, bob, 9000)
    direct = app.send_message(db, ann, "test", 9010, recipient_id=bob)
    return bob not in pushed(db, direct)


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
