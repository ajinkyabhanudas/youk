import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])


def typed():
    """Type /encrypt as the room's admin. Returns (room is encrypted, line shown, next message is encrypted)."""
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    room = app.create_room(db, "Design", "ana")
    other = app.create_room(db, "Lunch", "ana")
    line = app.type_in_room(db, room, "ana", "/encrypt")
    app.type_in_room(db, room, "ana", "hello")
    sent = db.execute("SELECT encrypted FROM messages WHERE body = 'hello'").fetchone()[0]
    return app.room_settings(db, room)["encrypted"] and not app.room_settings(db, other)["encrypted"], line, sent


def listed():
    import app
    return any(str(line).startswith("/encrypt") for line in app.command_help())


def works():
    on, line, sent = typed()
    return on and bool(line) and bool(sent) and listed()


def present():
    """There is a second way to switch encryption on, next to the one in the room settings."""
    return listed() or typed()[0]


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
