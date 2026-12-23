"""Team chat: channels, topics, messages and the left sidebar."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS subscriptions (user_id INTEGER, channel_id INTEGER);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, topic TEXT, sender_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS reads (user_id INTEGER, message_id INTEGER);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def add_channel(db, name):
    return db.execute("INSERT INTO channels (name) VALUES (?)", (name,)).lastrowid


def subscribe(db, user_id, channel_id):
    db.execute("INSERT INTO subscriptions VALUES (?, ?)", (user_id, channel_id))


def send(db, channel_id, topic, sender_id, body):
    return db.execute("INSERT INTO messages (channel_id, topic, sender_id, body) VALUES (?, ?, ?, ?)",
                      (channel_id, topic, sender_id, body)).lastrowid


def mark_read(db, user_id, message_id):
    db.execute("INSERT INTO reads VALUES (?, ?)", (user_id, message_id))


def unread(db, user_id, channel_id, topic=None):
    sql = ("SELECT COUNT(*) n FROM messages m WHERE channel_id = ? AND sender_id != ?"
           " AND id NOT IN (SELECT message_id FROM reads WHERE user_id = ?)")
    args = [channel_id, user_id, user_id]
    if topic is not None:
        sql, args = sql + " AND topic = ?", args + [topic]
    return db.execute(sql, args).fetchone()["n"]


def channel_rows(db, user_id, channel_id, limit=None):
    """A channel's sidebar row followed by its topics, most recently active first."""
    name = db.execute("SELECT name FROM channels WHERE id = ?", (channel_id,)).fetchone()["name"]
    rows = [{"kind": "channel", "text": "#" + name, "unread": unread(db, user_id, channel_id)}]
    topics = db.execute("SELECT topic FROM messages WHERE channel_id = ? GROUP BY topic"
                        " ORDER BY MAX(id) DESC", (channel_id,)).fetchall()
    for t in topics[:limit]:
        rows.append({"kind": "topic", "text": t["topic"], "unread": unread(db, user_id, channel_id, t["topic"])})
    return rows


def sidebar(db, user_id, open_channel_id=None):
    """All the user's channels; the open one shows its five latest topics."""
    result = []
    for c in db.execute("SELECT c.id FROM channels c JOIN subscriptions s ON s.channel_id = c.id"
                        " WHERE s.user_id = ? ORDER BY c.name", (user_id,)).fetchall():
        result += channel_rows(db, user_id, c["id"], 5 if c["id"] == open_channel_id else 0)
    return result


def zoomed_sidebar(db, user_id, channel_id):
    channel, *topics = channel_rows(db, user_id, channel_id)
    return [channel, {"kind": "heading", "text": "TOPICS"}] + topics
