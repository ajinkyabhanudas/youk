import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])


def setup():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    ids = [app.add_person(db, n) for n in ("Ana", "Ben", "Cleo")]
    record = app.add_record(db, "order", "SO-1")
    channel = app.add_channel(db, "sales", ids)
    app.follow_with_channel(db, record, channel)
    return app, db, ids, record, channel


def works():
    app, db, ids, record, channel = setup()
    other = app.add_record(db, "order", "SO-2")
    app.follow(db, record, ids[1])
    app.post_on_record(db, other, ids[0], "elsewhere")
    app.post_on_record(db, record, ids[0], "Contract signed")
    shown = app.channel_messages(db, channel)
    return (sum("Contract signed" in str(m) for m in shown) == 1 and not any("elsewhere" in str(m) for m in shown)
            and any("Contract signed" in str(m) for m in app.inbox(db, ids[1])))


def present():
    """A run of routine posts lands in front of channel members who never followed the record."""
    app, db, ids, record, channel = setup()
    for n in range(8):
        app.post_on_record(db, record, ids[0], "routine update %d" % n)
    return sum("routine update" in str(m) for m in app.channel_messages(db, channel)) > 2


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
