import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])


def fresh():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    return app, db


def person(login):
    return {"login": login, "name": login.title(), "mail": login + "@example.com"}


def works():
    app, db = fresh()
    ana, ben = person("ana"), person("ben")

    def statuses():
        return [app.get_user(db, login)["status"] for login in ("ana", "ben")]
    app.sync_directory(db, [ana, ben])
    if statuses() != ["active", "active"]:
        return False
    app.sync_directory(db, [ana])
    if statuses() != ["active", "inactive"]:
        return False
    app.sync_directory(db, [ana, ben])
    return statuses() == ["active", "active"]


def present():
    """An account an administrator switched off comes back by itself."""
    app, db = fresh()
    everyone = [person("ana"), person("cleo")]
    app.sync_directory(db, everyone)
    app.set_status(db, app.get_user(db, "cleo")["id"], "inactive", "admin")
    for _ in range(2):
        app.sync_directory(db, everyone)
        if app.can_sign_in(db, "cleo"):
            return True
    return False


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
