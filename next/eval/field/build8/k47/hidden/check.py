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


EARLIER = "Which hive should I buy?"


def mail():
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@x.test")
    bob = app.add_user(db, "Bob", "bob@x.test")
    post = app.reply(db, app.start_topic(db, ann, "Bees", EARLIER), bob, "A wooden one")
    sent = db.execute("SELECT body FROM outbox WHERE recipient = 'ann@x.test'").fetchall()
    return sent[0]["body"], app.reply_email_body(db, post), len(sent)


def works():
    sent, body, count = mail()
    if count != 1:
        return False
    for text in (sent, body):
        low = text.lower()
        if not 0 <= low.find("a wooden one") < low.find("in reply to") < low.find(EARLIER.lower()):
            return False
    return True


def regret():
    sent = mail()[0].lower()
    return "in reply to" in sent or EARLIER.lower() in sent


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
