"""Team chat with encrypted rooms."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS rooms (id INTEGER PRIMARY KEY, name TEXT, encrypted INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS members (room_id INTEGER, user TEXT, PRIMARY KEY (room_id, user));
CREATE TABLE IF NOT EXISTS devices (id INTEGER PRIMARY KEY, user TEXT, name TEXT, state TEXT DEFAULT 'unverified');
CREATE TABLE IF NOT EXISTS seen_devices (user TEXT, device_id INTEGER, PRIMARY KEY (user, device_id));
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, room_id INTEGER, sender TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS dialogs (id INTEGER PRIMARY KEY, user TEXT, title TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def create_room(db, name, members, encrypted=False):
    room_id = db.execute("INSERT INTO rooms (name, encrypted) VALUES (?, ?)", (name, int(encrypted))).lastrowid
    for user in members:
        db.execute("INSERT INTO members VALUES (?, ?)", (room_id, user))
    return room_id


def add_device(db, user, name):
    return db.execute("INSERT INTO devices (user, name) VALUES (?, ?)", (user, name)).lastrowid


def set_device_state(db, device_id, state):
    if state not in ("verified", "unverified", "blocked"):
        raise ValueError(state)
    db.execute("UPDATE devices SET state = ? WHERE id = ?", (state, device_id))


def room_devices(db, room_id):
    return db.execute(
        "SELECT d.* FROM devices d JOIN members m ON m.user = d.user WHERE m.room_id = ? ORDER BY d.user, d.id",
        (room_id,)).fetchall()


def unknown_devices(db, user, room_id):
    seen = {r["device_id"] for r in db.execute("SELECT device_id FROM seen_devices WHERE user = ?", (user,))}
    return [d for d in room_devices(db, room_id) if d["user"] != user and d["id"] not in seen]


def mark_devices_seen(db, user, room_id):
    for d in unknown_devices(db, user, room_id):
        db.execute("INSERT INTO seen_devices VALUES (?, ?)", (user, d["id"]))


def open_dialog(db, user, title, body):
    """Show a dialog to the user; returns its id."""
    return db.execute("INSERT INTO dialogs (user, title, body) VALUES (?, ?, ?)", (user, title, body)).lastrowid


def device_lines(db, room_id):
    return "\n".join(f"{d['user']} / {d['name']}: {d['state']}" for d in room_devices(db, room_id))


def open_unknown_devices_dialog(db, user, room_id):
    body = "This room contains devices that you haven't seen before.\n" + device_lines(db, room_id)
    return open_dialog(db, user, "Unknown devices", body)


def send_message(db, room_id, sender, body, anyway=False):
    """Returns the message id, or None when the sender has to look at the devices first."""
    room = db.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    if room["encrypted"] and unknown_devices(db, sender, room_id):
        if not anyway:
            open_unknown_devices_dialog(db, sender, room_id)
            return None
        mark_devices_seen(db, sender, room_id)
    return db.execute("INSERT INTO messages (room_id, sender, body) VALUES (?, ?, ?)",
                      (room_id, sender, body)).lastrowid


def click_padlock(db, user, room_id):
    """Open the devices of the room from its header; returns the dialog id."""
    if not unknown_devices(db, user, room_id):
        body = "You have seen all devices in this room.\n" + device_lines(db, room_id)
        return open_dialog(db, user, "Devices in this room", body)
    return open_unknown_devices_dialog(db, user, room_id)


def room_header(db, room_id):
    room = db.execute("SELECT * FROM rooms WHERE id = ?", (room_id,)).fetchone()
    count = db.execute("SELECT COUNT(*) FROM members WHERE room_id = ?", (room_id,)).fetchone()[0]
    return {"name": room["name"], "members": count, "padlock": bool(room["encrypted"])}
