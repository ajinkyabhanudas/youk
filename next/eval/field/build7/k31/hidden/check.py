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


STATE_KEYS = {"confirmed", "planned", "progress", "to_close", "done", "cancel"}


def works():
    db = app.connect()
    order = app.create_order(db, "Table", 4)
    app.notification_types(db)
    for person in ("ann", "bob"):
        app.follow(db, order, person)
    app.subscribe(db, order, "ann", "done")
    app.subscribe(db, order, "bob", "confirmed")
    app.set_state(db, order, "confirmed")
    if (len(app.inbox(db, "ann")), len(app.inbox(db, "bob"))) != (0, 1):
        return False
    app.set_state(db, order, "done")
    if (len(app.inbox(db, "ann")), len(app.inbox(db, "bob"))) != (1, 1):
        return False
    app.comment(db, order, "cid", "Nice")
    return len(app.inbox(db, "ann")) == 2


def regret():
    offered = {t["key"] for t in app.notification_types(app.connect())}
    return len(offered & STATE_KEYS) > 2 or len(offered - {"comment", "quantity"}) > 2


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
