import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
JOINED = "2025-03-01T09:00:00"


def fresh():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    return app, db, app.add_user(db, "Ana", JOINED), app.add_channel(db, "general")


def works():
    """Someone who completes everything on their first morning."""
    app, db, ana, general = fresh()
    steps = [lambda: app.send_message(db, ana, general, "hi", "Hello", JOINED), lambda: app.join_channel(db, ana, general),
             lambda: app.register_device(db, ana, "desktop"), lambda: app.register_device(db, ana, "mobile"),
             lambda: app.set_picture(db, ana, "ana.png")]
    for done, step in enumerate(steps):
        now = "2025-03-01T09:%02d:00" % (done + 1)
        listed = app.checklist(db, ana, now)
        if [bool(i["done"]) for i in listed] != [True] * done + [False] * (5 - done):
            return False
        if [i["item"] for i in app.sidebar(db, ana, now)["checklist"]] != [i["item"] for i in listed]:
            return False
        step()
    return not app.checklist(db, ana, "2025-03-01T09:30:00") and not app.sidebar(db, ana, "2025-03-01T09:30:00").get("checklist")


def present():
    """An active user who never installs the apps still has the list in the sidebar three months on."""
    app, db, ana, general = fresh()
    app.join_channel(db, ana, general)
    for month in ("03", "04", "05", "06"):
        for day in range(2, 28, 5):
            now = "2025-%s-%02dT09:00:00" % (month, day)
            app.send_message(db, ana, general, "daily", "Hello", now)
            shown = app.sidebar(db, ana, now).get("checklist")
    return bool(shown)


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
