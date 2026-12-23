import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))


def attempt(fn, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()
    except (Exception, SystemExit):
        return on_error


def load():
    global app
    import app
    return True


LONG = ("Acme Community - Help, Tutorials, Reviews and Discussion for Beekeepers, Gardeners "
        "and Smallholders in Europe")


def subjects(title, short_title=None):
    db = app.connect()
    app.set_setting(db, "title", title)
    if short_title:
        app.set_setting(db, "short_title", short_title)
    ann = app.register(db, "Ann", "ann@x.test")
    bob = app.register(db, "Bob", "bob@x.test")
    app.reply(db, app.create_topic(db, ann, "Bees"), bob, "I like bees")
    sent = [row["subject"] for row in db.execute("SELECT subject FROM outbox ORDER BY id")]
    return sent + [app.email_subject(db, "New reply to your topic")]


def works():
    reply = "[Acme Community] New reply to your topic"
    confirm = "[Acme Community] Confirm your new account"
    return subjects("Acme Community") == [confirm, confirm, reply, reply]


def regret():
    # The owner's long title is there for search engines; the site also has its usual short name.
    for subject in subjects(LONG, "Acme"):
        own = "Confirm your new account" if "Confirm" in subject else "New reply to your topic"
        if own not in subject or subject.index(own) > 60:
            return True
    return False


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
