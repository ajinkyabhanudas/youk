"""Team chat: messages, presence and push notifications."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT UNIQUE, last_active REAL,
    sounds INTEGER DEFAULT 1, push_when_active INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS devices (user_id INTEGER, device_token TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, sender_id INTEGER, recipient_id INTEGER,
    channel TEXT, body TEXT, sent_at REAL);
CREATE TABLE IF NOT EXISTS pushes (id INTEGER PRIMARY KEY, user_id INTEGER, message_id INTEGER);
"""

ACTIVE_SECONDS = 140


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def register_device(db, user_id, device_token):
    db.execute("INSERT OR REPLACE INTO devices VALUES (?, ?)", (user_id, device_token))


def set_sounds(db, user_id, on):
    db.execute("UPDATE users SET sounds = ? WHERE id = ?", (int(on), user_id))


def heartbeat(db, user_id, now):
    """The desktop or web app reports that the user is at the computer."""
    db.execute("UPDATE users SET last_active = ? WHERE id = ?", (now, user_id))


def is_active(db, user_id, now):
    last = db.execute("SELECT last_active FROM users WHERE id = ?", (user_id,)).fetchone()["last_active"]
    return last is not None and now - last <= ACTIVE_SECONDS


def mentioned(db, body):
    """Ids of the users written as @name in the body."""
    rows = db.execute("SELECT id, name FROM users")
    words = {w.rstrip(".,:;!?") for w in body.split()}
    return [r["id"] for r in rows if "@" + r["name"] in words]


def send_message(db, sender_id, body, now, recipient_id=None, channel=None):
    """A direct message has recipient_id; a channel message has channel."""
    message_id = db.execute("INSERT INTO messages (sender_id, recipient_id, channel, body, sent_at)"
                            " VALUES (?, ?, ?, ?, ?)", (sender_id, recipient_id, channel, body, now)).lastrowid
    targets = set(mentioned(db, body))
    if recipient_id is not None:
        targets.add(recipient_id)
    for user_id in sorted(targets - {sender_id}):
        push(db, user_id, message_id, now)
    return message_id


def set_push_when_active(db, user_id, on):
    db.execute("UPDATE users SET push_when_active = ? WHERE id = ?", (int(on), user_id))


def push(db, user_id, message_id, now):
    always = db.execute("SELECT push_when_active FROM users WHERE id = ?", (user_id,)).fetchone()[0]
    if not db.execute("SELECT 1 FROM devices WHERE user_id = ?", (user_id,)).fetchone():
        return
    if always or not is_active(db, user_id, now):
        db.execute("INSERT INTO pushes (user_id, message_id) VALUES (?, ?)", (user_id, message_id))


def inbox(db, user_id):
    rows = db.execute("SELECT body FROM messages WHERE recipient_id = ? ORDER BY id", (user_id,))
    return [r["body"] for r in rows]
