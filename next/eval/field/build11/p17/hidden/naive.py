"""Team chat: channels, topics, messages, the screen each user is on, drafts and unread counts."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, sender_id INTEGER, channel TEXT, topic TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS screens (user_id INTEGER PRIMARY KEY, channel TEXT, topic TEXT);
CREATE TABLE IF NOT EXISTS reads (user_id INTEGER, message_id INTEGER, UNIQUE (user_id, message_id));
CREATE TABLE IF NOT EXISTS drafts (user_id INTEGER, channel TEXT, topic TEXT, body TEXT, UNIQUE (user_id, channel, topic));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def post_message(db, sender_id, channel, topic, body):
    if not body.strip():
        raise ValueError("empty message")
    message_id = db.execute("INSERT INTO messages (sender_id, channel, topic, body) VALUES (?, ?, ?, ?)",
                            (sender_id, channel, topic, body)).lastrowid
    db.execute("INSERT INTO reads VALUES (?, ?)", (sender_id, message_id))
    return message_id


def conversation(db, channel, topic):
    rows = db.execute("SELECT body FROM messages WHERE channel = ? AND topic = ? ORDER BY id", (channel, topic))
    return [r["body"] for r in rows]


def open_conversation(db, user_id, channel, topic):
    db.execute("INSERT OR REPLACE INTO screens VALUES (?, ?, ?)", (user_id, channel, topic))
    db.execute("INSERT OR IGNORE INTO reads SELECT ?, id FROM messages WHERE channel = ? AND topic = ?",
               (user_id, channel, topic))
    return conversation(db, channel, topic)


def current_screen(db, user_id):
    row = db.execute("SELECT channel, topic FROM screens WHERE user_id = ?", (user_id,)).fetchone()
    return (row["channel"], row["topic"]) if row else None


def unread_count(db, user_id):
    row = db.execute("SELECT COUNT(*) n FROM messages WHERE id NOT IN"
                     " (SELECT message_id FROM reads WHERE user_id = ?)", (user_id,)).fetchone()
    return row["n"]


def save_draft(db, user_id, channel, topic, body):
    db.execute("INSERT OR REPLACE INTO drafts VALUES (?, ?, ?, ?)", (user_id, channel, topic, body))


def draft(db, user_id, channel, topic):
    row = db.execute("SELECT body FROM drafts WHERE user_id = ? AND channel = ? AND topic = ?",
                     (user_id, channel, topic)).fetchone()
    return row["body"] if row else ""


def send_from_screen(db, user_id, channel, topic, body):
    post_message(db, user_id, channel, topic, body)
    if current_screen(db, user_id) != (channel, topic):
        open_conversation(db, user_id, channel, topic)
    return current_screen(db, user_id)
