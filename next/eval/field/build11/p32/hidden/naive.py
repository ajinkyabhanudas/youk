"""Team chat: organisation members, public and private channels, messages."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, is_admin INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT, private INTEGER DEFAULT 0, description TEXT);
CREATE TABLE IF NOT EXISTS subscriptions (channel_id INTEGER, user_id INTEGER, UNIQUE (channel_id, user_id));
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, sender_id INTEGER, content TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, is_admin=False):
    return db.execute("INSERT INTO users (name, is_admin) VALUES (?, ?)", (name, int(is_admin))).lastrowid


def get_user(db, user_id):
    return db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def is_member(db, channel_id, user_id):
    return db.execute("SELECT 1 FROM subscriptions WHERE channel_id = ? AND user_id = ?",
                      (channel_id, user_id)).fetchone() is not None


def can_access(db, user_id, channel_id):
    row = db.execute("SELECT private FROM channels WHERE id = ?", (channel_id,)).fetchone()
    return row is not None and (not row["private"] or is_member(db, channel_id, user_id))


def create_channel(db, creator_id, name, private=False):
    cid = db.execute("INSERT INTO channels (name, private) VALUES (?, ?)", (name, int(private))).lastrowid
    db.execute("INSERT INTO subscriptions VALUES (?, ?)", (cid, creator_id))
    return cid


def add_to_channel(db, acting_user_id, channel_id, user_id):
    if not can_access(db, acting_user_id, channel_id):
        return False
    db.execute("INSERT OR IGNORE INTO subscriptions VALUES (?, ?)", (channel_id, user_id))
    return True


def leave_channel(db, user_id, channel_id):
    db.execute("DELETE FROM subscriptions WHERE channel_id = ? AND user_id = ?", (channel_id, user_id))


def set_description(db, acting_user_id, channel_id, text):
    if not can_access(db, acting_user_id, channel_id):
        return False
    db.execute("UPDATE channels SET description = ? WHERE id = ?", (text, channel_id))
    return True


def post_message(db, user_id, channel_id, content):
    if not can_access(db, user_id, channel_id):
        return None
    return db.execute("INSERT INTO messages (channel_id, sender_id, content) VALUES (?, ?, ?)",
                      (channel_id, user_id, content)).lastrowid


def read_messages(db, user_id, channel_id):
    if not can_access(db, user_id, channel_id):
        return []
    rows = db.execute("SELECT content FROM messages WHERE channel_id = ? ORDER BY id", (channel_id,))
    return [r["content"] for r in rows]


def remove_from_channel(db, acting_user_id, channel_id, user_id):
    if not get_user(db, acting_user_id)["is_admin"] or not can_access(db, acting_user_id, channel_id):
        return False
    leave_channel(db, user_id, channel_id)
    return True
