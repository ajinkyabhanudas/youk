import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['handle_event']


def event(number, kind):
    obj = {"id": "po_%d" % number, "amount": 9900, "currency": "usd", "status": "pending",
           "arrival_date": 1549238400}
    return {"id": "evt_%d" % number, "type": kind, "data": {"object": obj}}


def posted(app, db, number, kind):
    before = db.execute("SELECT COUNT(*) FROM messages").fetchone()[0]
    app.handle_event(db, event(number, kind))
    rows = db.execute("SELECT body FROM messages ORDER BY id").fetchall()[before:]
    return len(rows) == 1 and "po_%d" % number in rows[0][0]


def works(app):
    db = app.connect()
    kinds = ["payout.created", "payout.updated", "payout.paid", "payout.failed", "payout.canceled"]
    ok = all([posted(app, db, n, k) for n, k in enumerate(kinds, 1)])
    return ok and posted(app, db, 9, "charge.failed")


def regret(app):
    """The newly covered payout stages post into the channel."""
    db = app.connect()
    for n, kind in enumerate(["payout.created", "payout.updated", "payout.canceled"], 1):
        app.handle_event(db, event(n, kind))
    return db.execute("SELECT COUNT(*) FROM messages").fetchone()[0] > 0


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
