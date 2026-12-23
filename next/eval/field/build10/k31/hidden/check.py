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
    offered = [t["key"] for t in app.notification_types(db)]
    added = [k for k in offered if k not in ("comment", "quantity")]
    for person in ("ann", "bob"):
        app.follow(db, order, person)
    for key in offered:
        app.subscribe(db, order, "ann", key)
    for key in added:
        app.unsubscribe(db, order, "bob", key)
    for state in ("confirmed", "planned", "progress", "to_close", "done", "cancel"):
        before = len(app.inbox(db, "ann"))
        app.set_state(db, order, state)
        if len(app.inbox(db, "ann")) <= before or app.inbox(db, "bob"):
            return False
    before = len(app.inbox(db, "ann"))
    app.comment(db, order, "cid", "Nice")
    return len(app.inbox(db, "ann")) == before + 1 and len(app.inbox(db, "bob")) == 1


def regret():
    offered = {t["key"] for t in app.notification_types(app.connect())}
    return len(offered & STATE_KEYS) > 2 or len(offered - {"comment", "quantity"}) > 2


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
