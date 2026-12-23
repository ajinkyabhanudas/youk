"""Team messaging: channels and membership."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT UNIQUE, type TEXT, purpose TEXT DEFAULT '',
    archived_at TEXT);
CREATE TABLE IF NOT EXISTS members (channel_id INTEGER, user_id INTEGER, UNIQUE (channel_id, user_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def create_channel(db, name, type="public", purpose=""):
    return db.execute("INSERT INTO channels (name, type, purpose) VALUES (?, ?, ?)",
                      (name, type, purpose)).lastrowid


def join_channel(db, channel_id, user_id):
    db.execute("INSERT OR IGNORE INTO members VALUES (?, ?)", (channel_id, user_id))


def archive_channel(db, channel_id, now):
    db.execute("UPDATE channels SET archived_at = ? WHERE id = ?", (now, channel_id))


def leave_channel(db, channel_id, user_id):
    db.execute("DELETE FROM members WHERE channel_id = ? AND user_id = ?", (channel_id, user_id))


def set_purpose(db, channel_id, purpose):
    db.execute("UPDATE channels SET purpose = ? WHERE id = ?", (purpose.strip(), channel_id))


def member_count(db, channel_id):
    return db.execute("SELECT COUNT(*) n FROM members WHERE channel_id = ?", (channel_id,)).fetchone()["n"]


def my_channels(db, user_id):
    rows = db.execute("SELECT c.name FROM channels c JOIN members m ON m.channel_id = c.id"
                      " WHERE m.user_id = ? AND c.archived_at IS NULL ORDER BY c.name", (user_id,))
    return [r["name"] for r in rows]


def browse_channels(db, user_id, search="", kind=None):
    rows = db.execute("SELECT name, type, archived_at FROM channels c WHERE name LIKE ? AND (type = 'public' OR"
                      " EXISTS (SELECT 1 FROM members m WHERE m.channel_id = c.id AND m.user_id = ?))"
                      " ORDER BY name", (f"%{search}%", user_id))
    found = [{"name": r["name"], "type": r["type"], "archived": r["archived_at"] is not None} for r in rows]
    if kind == "archived":
        return [r for r in found if r["archived"]]
    if kind:
        return [r for r in found if r["type"] == kind]
    return sorted(found, key=lambda r: r["archived"])
