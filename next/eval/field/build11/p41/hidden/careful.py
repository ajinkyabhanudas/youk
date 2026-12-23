"""Team chat: channels, subscriptions, topics, muting and notifications."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT UNIQUE, private INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS subscriptions (user_id INTEGER, channel_id INTEGER, UNIQUE (user_id, channel_id));
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, sender_id INTEGER, channel_id INTEGER, topic TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS muted_topics (user_id INTEGER, channel_id INTEGER, topic TEXT, UNIQUE (user_id, channel_id, topic));
CREATE TABLE IF NOT EXISTS notifications (user_id INTEGER, message_id INTEGER);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def add_channel(db, name, private=False):
    return db.execute("INSERT INTO channels (name, private) VALUES (?, ?)", (name, int(private))).lastrowid


def subscribe(db, user_id, channel_id):
    db.execute("INSERT OR IGNORE INTO subscriptions VALUES (?, ?)", (user_id, channel_id))


def is_subscribed(db, user_id, channel_id):
    return db.execute("SELECT 1 FROM subscriptions WHERE user_id = ? AND channel_id = ?",
                      (user_id, channel_id)).fetchone() is not None


def can_read(db, user_id, channel_id):
    channel = db.execute("SELECT private FROM channels WHERE id = ?", (channel_id,)).fetchone()
    return channel is not None and (not channel["private"] or is_subscribed(db, user_id, channel_id))


def is_muted(db, user_id, channel_id, topic):
    return db.execute("SELECT 1 FROM muted_topics WHERE user_id = ? AND channel_id = ? AND topic = ?",
                      (user_id, channel_id, topic)).fetchone() is not None


def mute_topic(db, user_id, channel_id, topic):
    db.execute("INSERT OR IGNORE INTO muted_topics VALUES (?, ?, ?)", (user_id, channel_id, topic))


def unmute_topic(db, user_id, channel_id, topic):
    db.execute("DELETE FROM muted_topics WHERE user_id = ? AND channel_id = ? AND topic = ?",
               (user_id, channel_id, topic))


def send_message(db, sender_id, channel_id, topic, body):
    message_id = db.execute("INSERT INTO messages (sender_id, channel_id, topic, body) VALUES (?, ?, ?, ?)",
                            (sender_id, channel_id, topic, body)).lastrowid
    subscribers = db.execute("SELECT user_id FROM subscriptions WHERE channel_id = ? AND user_id != ?",
                             (channel_id, sender_id)).fetchall()
    for row in subscribers:
        if not is_muted(db, row["user_id"], channel_id, topic):
            db.execute("INSERT INTO notifications VALUES (?, ?)", (row["user_id"], message_id))
    return message_id


def topic_messages(db, user_id, channel_id, topic):
    if not can_read(db, user_id, channel_id):
        return []
    rows = db.execute("SELECT body FROM messages WHERE channel_id = ? AND topic = ? ORDER BY id", (channel_id, topic))
    return [r["body"] for r in rows]


def press_mute_button(db, user_id, channel_id, topic):
    if is_muted(db, user_id, channel_id, topic):
        unmute_topic(db, user_id, channel_id, topic)
    else:
        mute_topic(db, user_id, channel_id, topic)


def topic_headers(db, user_id, channel_id):
    if not can_read(db, user_id, channel_id):
        return []
    rows = db.execute("SELECT topic FROM messages WHERE channel_id = ? GROUP BY topic ORDER BY MIN(id)", (channel_id,))
    headers = []
    for row in rows.fetchall():
        label = "Unmute" if is_muted(db, user_id, channel_id, row["topic"]) else "Mute"
        buttons = [label] if is_subscribed(db, user_id, channel_id) else []
        headers.append({"topic": row["topic"], "buttons": buttons})
    return headers
