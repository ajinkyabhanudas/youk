"""Team chat: streams, messages and unread counts."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS streams (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS subscriptions (user_id INTEGER, stream_id INTEGER, muted INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, sender_id INTEGER, stream_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS unread (user_id INTEGER, message_id INTEGER);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def add_stream(db, name):
    return db.execute("INSERT INTO streams (name) VALUES (?)", (name,)).lastrowid


def subscribe(db, user_id, stream_id):
    db.execute("INSERT INTO subscriptions (user_id, stream_id) VALUES (?, ?)", (user_id, stream_id))


def mute_stream(db, user_id, stream_id):
    db.execute("UPDATE subscriptions SET muted = 1 WHERE user_id = ? AND stream_id = ?", (user_id, stream_id))


def post_message(db, sender_id, stream_id, body):
    message_id = db.execute("INSERT INTO messages (sender_id, stream_id, body) VALUES (?, ?, ?)",
                            (sender_id, stream_id, body)).lastrowid
    db.execute("INSERT INTO unread SELECT user_id, ? FROM subscriptions WHERE stream_id = ? AND user_id != ?",
               (message_id, stream_id, sender_id))
    return message_id


def send_private(db, sender_id, recipient_id, body):
    message_id = db.execute("INSERT INTO messages (sender_id, body) VALUES (?, ?)", (sender_id, body)).lastrowid
    db.execute("INSERT INTO unread VALUES (?, ?)", (recipient_id, message_id))
    return message_id


def read_message(db, user_id, message_id):
    db.execute("DELETE FROM unread WHERE user_id = ? AND message_id = ?", (user_id, message_id))


def sidebar_counts(db, user_id):
    """Unread numbers next to each entry in the left sidebar."""
    rows = db.execute(
        "SELECT COALESCE(s.name, 'private') AS name, COUNT(*) AS n FROM unread u"
        " JOIN messages m ON m.id = u.message_id LEFT JOIN streams s ON s.id = m.stream_id"
        " LEFT JOIN subscriptions b ON b.stream_id = m.stream_id AND b.user_id = u.user_id"
        " WHERE u.user_id = ? AND COALESCE(b.muted, 0) = 0 GROUP BY m.stream_id", (user_id,))
    return {r["name"]: r["n"] for r in rows}


def badge_count(db, user_id):
    """The number on the dock icon and in the notification bar."""
    return sum(sidebar_counts(db, user_id).values())


def return_dialog(db, user_id):
    n = db.execute("SELECT COUNT(*) n FROM unread WHERE user_id = ?", (user_id,)).fetchone()["n"]
    if n <= 100:
        return None
    return {"unread": n, "text": f"You have {n} unread messages. Mark them all as read?"}


def mark_all_read(db, user_id):
    db.execute("DELETE FROM unread WHERE user_id = ?", (user_id,))
