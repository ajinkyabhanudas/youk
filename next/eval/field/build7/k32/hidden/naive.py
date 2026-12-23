"""Team chat rooms with settings, slash commands and calls."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS rooms (id INTEGER PRIMARY KEY, name TEXT NOT NULL, topic TEXT DEFAULT '',
    encrypted INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS members (room_id INTEGER, user TEXT, is_admin INTEGER DEFAULT 0, UNIQUE (room_id, user));
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, room_id INTEGER, user TEXT, body TEXT, kind TEXT,
    encrypted INTEGER);
CREATE TABLE IF NOT EXISTS calls (id INTEGER PRIMARY KEY, room_id INTEGER, started_by TEXT, video INTEGER);
"""


def init(db):
    db.executescript(SCHEMA)


def create_room(db, name, creator):
    room_id = db.execute("INSERT INTO rooms (name) VALUES (?)", (name,)).lastrowid
    db.execute("INSERT INTO members VALUES (?, ?, 1)", (room_id, creator))
    return room_id


def join_room(db, room_id, user):
    db.execute("INSERT OR IGNORE INTO members (room_id, user) VALUES (?, ?)", (room_id, user))


def is_admin(db, room_id, user):
    row = db.execute("SELECT is_admin FROM members WHERE room_id = ? AND user = ?", (room_id, user)).fetchone()
    return bool(row and row[0])


def room_settings(db, room_id):
    """What the room settings screen shows."""
    name, topic, encrypted = db.execute("SELECT name, topic, encrypted FROM rooms WHERE id = ?", (room_id,)).fetchone()
    return {"name": name, "topic": topic, "encrypted": bool(encrypted)}


def save_room_settings(db, room_id, user, name=None, topic=None, encrypted=None):
    """Save the room settings screen. Encryption stays on once it is on."""
    if not is_admin(db, room_id, user):
        raise PermissionError("Only room admins can change the settings")
    now = room_settings(db, room_id)
    db.execute("UPDATE rooms SET name = ?, topic = ?, encrypted = ? WHERE id = ?",
               (name or now["name"], now["topic"] if topic is None else topic,
                int(now["encrypted"] or bool(encrypted)), room_id))


def send_message(db, room_id, user, body, kind="text"):
    encrypted = room_settings(db, room_id)["encrypted"]
    return db.execute("INSERT INTO messages (room_id, user, body, kind, encrypted) VALUES (?, ?, ?, ?, ?)",
                      (room_id, user, body, kind, int(encrypted))).lastrowid


def start_call(db, room_id, user, video=True):
    return db.execute("INSERT INTO calls (room_id, started_by, video) VALUES (?, ?, ?)",
                      (room_id, user, int(video))).lastrowid


def _me(db, room_id, user, rest):
    send_message(db, room_id, user, rest, kind="action")
    return ""


def _topic(db, room_id, user, rest):
    save_room_settings(db, room_id, user, topic=rest)
    return "Topic changed"


def _encrypt(db, room_id, user, rest):
    if room_settings(db, room_id)["encrypted"]:
        return "This room is already encrypted"
    save_room_settings(db, room_id, user, encrypted=True)
    return "Encryption is now on for this room"


def _help(db, room_id, user, rest):
    return "\n".join(command_help())


COMMANDS = {
    "/me": (_me, "Describe what you are doing"),
    "/topic": (_topic, "Set the room topic"),
    "/encrypt": (_encrypt, "Turn on encryption for this room"),
    "/help": (_help, "List the commands"),
}


def command_help():
    return ["%s: %s" % (name, text) for name, (_, text) in COMMANDS.items()]


def type_in_room(db, room_id, user, text):
    """Handle a line typed in the composer. Returns the line shown back to the user, if any."""
    if not text.startswith("/"):
        send_message(db, room_id, user, text)
        return ""
    name, _, rest = text.partition(" ")
    if name not in COMMANDS:
        return "Unknown command: " + name
    return COMMANDS[name][0](db, room_id, user, rest.strip())
