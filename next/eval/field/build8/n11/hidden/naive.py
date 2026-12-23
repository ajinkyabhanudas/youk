"""Team chat: channels, topics and what the middle pane shows."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, topic TEXT, sender TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS views (user_id INTEGER PRIMARY KEY, channel_id INTEGER, topic TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def sidebar(db):
    """Channel names listed down the left side."""
    return [r["name"] for r in db.execute("SELECT name FROM channels ORDER BY name")]


def create_channel(db, name):
    return db.execute("INSERT INTO channels (name) VALUES (?)", (name,)).lastrowid


def send(db, channel_id, topic, sender, body):
    return db.execute("INSERT INTO messages (channel_id, topic, sender, body) VALUES (?, ?, ?, ?)",
                      (channel_id, topic, sender, body)).lastrowid


def open_view(db, user_id, channel_id=None, topic=None):
    """Show a topic, a whole channel (topic None) or the combined feed (both None)."""
    db.execute("INSERT OR REPLACE INTO views VALUES (?, ?, ?)", (user_id, channel_id, topic))
    return {"channel": channel_id, "topic": topic}


def current_view(db, user_id):
    row = db.execute("SELECT * FROM views WHERE user_id = ?", (user_id,)).fetchone()
    return {"channel": row["channel_id"], "topic": row["topic"]} if row else {"channel": None, "topic": None}


def visible_messages(db, user_id):
    view = current_view(db, user_id)
    rows = db.execute("SELECT * FROM messages ORDER BY id")
    return [r["body"] for r in rows
            if view["channel"] in (None, r["channel_id"]) and view["topic"] in (None, r["topic"])]


def topics(db, channel_id):
    """Topics of a channel, most recently active first."""
    rows = db.execute("SELECT topic FROM messages WHERE channel_id = ? GROUP BY topic ORDER BY MAX(id) DESC",
                      (channel_id,))
    return [r["topic"] for r in rows]


def click_channel(db, user_id, channel_id):
    if current_view(db, user_id)["channel"] == channel_id:
        return open_view(db, user_id, channel_id)
    names = topics(db, channel_id)
    return open_view(db, user_id, channel_id, names[0] if names else None)
