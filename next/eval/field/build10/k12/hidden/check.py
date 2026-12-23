import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
NOW = "2025-03-01T08:00"


def fresh():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    return app, db, app.add_user(db, "Ana")


def works():
    app, db, ana = fresh()
    ben = app.add_user(db, "Ben")
    app.create_event(db, ana, "Demo", "2025-03-05T10:00", ["bo@example.com", "cy@example.com"])
    app.create_event(db, ana, "Review", "2025-04-05T10:00")
    app.create_event(db, ben, "Private", "2025-03-06T10:00")
    if app.connect_calendar(db, ana, "ana@ext", NOW) != 2:
        return False
    rows = db.execute("SELECT title, starts_at, attendees FROM external_events ORDER BY starts_at").fetchall()
    if [r[:2] for r in rows] != [("Demo", "2025-03-05T10:00"), ("Review", "2025-04-05T10:00")]:
        return False
    if sorted(rows[0][2].split(",")) != ["bo@example.com", "cy@example.com"]:
        return False
    app.disconnect_calendar(db, ana)
    if app.connect_calendar(db, ana, "ana@ext", "2025-03-02T08:00") != 0:
        return False
    app.create_event(db, ana, "Later", "2025-05-05T10:00", ["bo@example.com"])
    return db.execute("SELECT COUNT(*) FROM external_mail WHERE subject = 'Invitation: Later'").fetchone()[0] == 1


def present():
    """Attendees of events long past receive mail because someone connected a calendar."""
    app, db, ana = fresh()
    old = [app.create_event(db, ana, "Old %d" % n, "2023-0%d-05T10:00" % n, ["bo@example.com"]) for n in range(1, 7)]
    app.create_event(db, ana, "Demo", "2025-03-05T10:00")
    app.connect_calendar(db, ana, "ana@ext", NOW)
    return any(row[0] in old for row in db.execute("SELECT event_id FROM external_mail"))


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
