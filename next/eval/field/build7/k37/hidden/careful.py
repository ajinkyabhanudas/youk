"""Team chat: rooms, messages, connected clients and calls."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS rooms (id INTEGER PRIMARY KEY, name TEXT, encrypted INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS members (room_id INTEGER, user_id INTEGER, UNIQUE (room_id, user_id));
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, room_id INTEGER, user_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS clients (id INTEGER PRIMARY KEY, user_id INTEGER, viewing_room INTEGER,
    platform TEXT, locale TEXT, color_scheme TEXT, reduced_motion INTEGER, time_format TEXT);
CREATE TABLE IF NOT EXISTS calls (id INTEGER PRIMARY KEY, room_id INTEGER, started_by INTEGER, active INTEGER);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def create_room(db, name, user_ids, encrypted=True):
    room_id = db.execute("INSERT INTO rooms (name, encrypted) VALUES (?, ?)", (name, int(encrypted))).lastrowid
    for user_id in user_ids:
        db.execute("INSERT INTO members VALUES (?, ?)", (room_id, user_id))
    return room_id


def is_member(db, room_id, user_id):
    return db.execute("SELECT 1 FROM members WHERE room_id = ? AND user_id = ?", (room_id, user_id)).fetchone() is not None


def connect_client(db, user_id, platform="web", locale="en", color_scheme="light", reduced_motion=False,
                   time_format="24h"):
    """A browser or desktop app comes online and reports what its system is set to."""
    return db.execute(
        "INSERT INTO clients (user_id, platform, locale, color_scheme, reduced_motion, time_format)"
        " VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, platform, locale, color_scheme, int(reduced_motion), time_format)).lastrowid


def view_room(db, client_id, room_id):
    client = db.execute("SELECT user_id FROM clients WHERE id = ?", (client_id,)).fetchone()
    if room_id is not None and not is_member(db, room_id, client["user_id"]):
        raise ValueError("Not a member of this room")
    db.execute("UPDATE clients SET viewing_room = ? WHERE id = ?", (room_id, client_id))


def appearance(db, client_id):
    """Theme and formats the client is drawn with."""
    row = db.execute("SELECT color_scheme, locale, time_format FROM clients WHERE id = ?", (client_id,)).fetchone()
    return {"theme": "dark" if row["color_scheme"] == "dark" else "light", "locale": row["locale"],
            "time_format": row["time_format"]}


def send_message(db, room_id, user_id, body):
    if not is_member(db, room_id, user_id):
        raise ValueError("Not a member of this room")
    return db.execute("INSERT INTO messages (room_id, user_id, body) VALUES (?, ?, ?)",
                      (room_id, user_id, body)).lastrowid


def timeline(db, room_id):
    rows = db.execute("SELECT u.name, m.body FROM messages m JOIN users u ON u.id = m.user_id"
                      " WHERE m.room_id = ? ORDER BY m.id", (room_id,))
    return [(r["name"], r["body"]) for r in rows]


def start_call(db, room_id, user_id):
    if db.execute("SELECT 1 FROM calls WHERE room_id = ? AND active = 1", (room_id,)).fetchone():
        raise ValueError("A call is already running")
    return db.execute("INSERT INTO calls (room_id, started_by, active) VALUES (?, ?, 1)", (room_id, user_id)).lastrowid


EFFECTS = {"\U0001F389": "confetti", "\U0001F386": "fireworks", "\u2744": "snowfall"}


def play_effects(db, message_id):
    """Animations a new message starts, one entry per client viewing its room."""
    message = db.execute("SELECT room_id, body FROM messages WHERE id = ?", (message_id,)).fetchone()
    effect = next((name for emoji, name in EFFECTS.items() if emoji in message["body"]), None)
    if effect is None:
        return []
    clients = db.execute("SELECT id FROM clients WHERE viewing_room = ? AND NOT reduced_motion ORDER BY id", (message["room_id"],))
    return [{"client_id": c["id"], "effect": effect} for c in clients]
