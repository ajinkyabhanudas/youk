import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['follow_banner']


TODAY, LATER = "2027-06-01", "2027-06-02"


def veteran(app, db, name):
    user = app.add_user(db, name, "2019-03-01", True)
    for i in range(25):
        app.send_message(db, user, "dev", "build", "note %d" % i, "2020-01-%02d" % (i + 1))
    app.set_topic_policy(db, user, "dev", "old", "mute")
    return user


def works(app):
    db = app.connect()
    ann, bob = veteran(app, db, "Ann"), veteran(app, db, "Bob")
    text = app.follow_banner(db, ann, TODAY)
    ok = isinstance(text, str) and "follow" in text.lower()
    app.dismiss_follow_banner(db, ann)
    return ok and not app.follow_banner(db, ann, TODAY) and not app.follow_banner(db, ann, LATER) \
        and bool(app.follow_banner(db, bob, LATER))


def regret(app):
    """Someone who has only just joined is shown the announcement."""
    db = app.connect()
    ann = veteran(app, db, "Ann")
    app.follow_banner(db, ann, TODAY)
    new = app.add_user(db, "Nia", LATER, True)
    return bool(app.follow_banner(db, new, LATER))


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
