import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])


def fresh():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    return app, db


def titles(app, db, staff, now):
    app.visit_admin(db, staff, now)
    return [e["title"] for e in app.whats_new(db, staff, now)]


def works():
    app, db = fresh()
    ana = app.add_staff(db, "Ana", "editor", "2025-01-01T09:00:00")
    ben = app.add_staff(db, "Ben", "author", "2025-01-01T09:00:00")
    for person in (ana, ben):
        titles(app, db, person, "2025-01-01T10:00:00")
    app.add_changelog_entry(db, "Polls", "2025-02-01T09:00:00")
    app.add_changelog_entry(db, "Audio", "2025-02-02T09:00:00")
    if titles(app, db, ana, "2025-02-03T09:00:00") != ["Audio", "Polls"]:
        return False
    app.mark_whats_new_seen(db, ana, "2025-02-03T09:01:00")
    if titles(app, db, ana, "2025-02-04T09:00:00") or titles(app, db, ben, "2025-02-04T09:00:00") != ["Audio", "Polls"]:
        return False
    app.add_changelog_entry(db, "Themes", "2025-03-01T09:00:00")
    return titles(app, db, ana, "2025-03-02T09:00:00") == ["Themes"]


def present():
    """Someone who has just joined is told about entries from before their account."""
    app, db = fresh()
    for n in range(1, 7):
        app.add_changelog_entry(db, "Old %d" % n, "2024-0%d-01T09:00:00" % n)
    new = app.add_staff(db, "Noor", "author", "2025-05-01T09:00:00")
    first = titles(app, db, new, "2025-05-01T09:05:00")
    return bool(first or titles(app, db, new, "2025-05-02T09:00:00"))


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
