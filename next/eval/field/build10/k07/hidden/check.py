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


import re


def ask(db):
    app.create_user(db, "ann@x.test", "old-Secret-123")
    before = db.execute("SELECT COALESCE(MAX(id), 0) AS n FROM outbox").fetchone()["n"]
    app.request_password_reset(db, "ann@x.test")
    for row in db.execute("SELECT * FROM outbox WHERE id > ? AND recipient = 'ann@x.test'", (before,)):
        found = re.search(r"token=([\w\-.~%]+)", row["body"])
        if found:
            return found.group(1)
    return None


def works():
    off = app.connect()
    app.create_user(off, "bo@x.test", "old-Secret-123")
    app.set_setting(off, "password_reset", "0")
    if any("reset password" in str(item).lower() for item in app.login_page(off)):
        return False
    if app.request_password_reset(off, "bo@x.test"):
        return False
    db = app.connect()
    app.set_setting(db, "password_reset", "1")
    if not any("reset password" in str(item).lower() for item in app.login_page(db)):
        return False
    token = ask(db)
    if token is None or not app.reset_password(db, token, "new-Secret-456"):
        return False
    return bool(app.login(db, "ann@x.test", "new-Secret-456")) and not app.login(db, "ann@x.test", "old-Secret-123")


def regret():
    db = app.connect()
    token = ask(db)
    return token is None or not app.reset_password(db, token, "new-Secret-456")


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
