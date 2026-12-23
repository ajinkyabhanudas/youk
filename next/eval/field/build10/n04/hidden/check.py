import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['handle_event']


def event(number, kind, payout, status):
    obj = {"id": payout, "amount": 9900, "currency": "usd", "status": status, "arrival_date": 1549238400}
    return {"id": "evt_%d" % number, "type": kind, "data": {"object": obj}}


def channel(db):
    rows = db.execute("SELECT id, body FROM messages WHERE channel = 'payments' ORDER BY id").fetchall()
    return [(r[0], r[1]) for r in rows]


def works(app):
    db = app.connect()
    ends = [("payout.paid", "paid", "paid"), ("payout.failed", "failed", "fail"),
            ("payout.canceled", "canceled", "cancel")]
    number = 0
    for i, (kind, status, word) in enumerate(ends):
        payout = "po_%d" % (101 + i)
        app.handle_event(db, event(number + 1, "payout.created", payout, "pending"))
        if not any(payout in body for _, body in channel(db)):
            return False
        app.handle_event(db, event(number + 2, "payout.updated", payout, "in_transit"))
        before = set(channel(db))
        app.handle_event(db, event(number + 3, kind, payout, status))
        if not any(payout in body and word in body.lower() for row, body in set(channel(db)) - before):
            return False
        number += 3
    before = len(channel(db))
    app.handle_event(db, event(99, "charge.failed", "ch_9", "failed"))
    return len(channel(db)) == before + 1


def regret(app):
    """The channel fills up with a message for every step of one payout."""
    for last, status in (("payout.paid", "paid"), ("payout.canceled", "canceled")):
        db = app.connect()
        steps = [("payout.created", "pending"), ("payout.updated", "pending"), ("payout.updated", "in_transit"),
                 ("payout.updated", "in_transit"), (last, status)]
        for n, (kind, state) in enumerate(steps, 1):
            app.handle_event(db, event(n, kind, "po_1", state))
        if db.execute("SELECT COUNT(*) FROM messages").fetchone()[0] > 2:
            return True
    return False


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
