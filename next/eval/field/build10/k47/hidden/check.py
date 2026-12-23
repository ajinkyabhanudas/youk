import contextlib
import io
import os
import re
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


EARLIER = ("Which hive should I buy? " + " ".join("Detail %d about my garden and my budget." % n for n in range(40))
           + " Thanks for reading to the very end.")


def mail():
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@x.test")
    bob = app.add_user(db, "Bob", "bob@x.test")
    post = app.reply(db, app.start_topic(db, ann, "Bees", EARLIER), bob, "A wooden one")
    sent = db.execute("SELECT body FROM outbox WHERE recipient = 'ann@x.test'").fetchall()
    return sent[0]["body"], app.reply_email_body(db, post), len(sent)


def plain(text):
    """Without quote marks and line wrapping."""
    return " ".join(w for w in text.split() if w not in (">", "|"))


def works():
    sent, body, count = mail()
    if count != 1:
        return False
    for text in (sent, body):
        shown = "Which hive should" in plain(text) or re.search(r"/t/1/1(?!\d)", text)
        if "A wooden one" not in text or not shown:
            return False
    return True


def regret():
    """The whole earlier post is carried along in the email."""
    text = plain(mail()[0])
    return "Detail 20 about my garden" in text or "to the very end" in text


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
