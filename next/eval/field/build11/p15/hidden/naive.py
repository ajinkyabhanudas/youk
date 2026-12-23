"""Team chat: channels, subscriptions, messages and the left sidebar."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS subscriptions (user_id INTEGER, channel_id INTEGER, in_home INTEGER DEFAULT 1,
    PRIMARY KEY (user_id, channel_id));
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, sender_id INTEGER, text TEXT);
CREATE TABLE IF NOT EXISTS stars (user_id INTEGER, message_id INTEGER);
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
    db.execute("INSERT OR REPLACE INTO subscriptions (user_id, channel_id) VALUES (?, ?)", (user_id, channel_id))


def hide_from_home(db, user_id, channel_id):
    db.execute("UPDATE subscriptions SET in_home = 0 WHERE user_id = ? AND channel_id = ?", (user_id, channel_id))


def send(db, channel_id, sender_id, text):
    return db.execute("INSERT INTO messages (channel_id, sender_id, text) VALUES (?, ?, ?)",
                      (channel_id, sender_id, text)).lastrowid


def star(db, user_id, message_id):
    db.execute("INSERT INTO stars VALUES (?, ?)", (user_id, message_id))


def home(db, user_id):
    rows = db.execute("SELECT m.* FROM messages m JOIN subscriptions s ON s.channel_id = m.channel_id"
                      " WHERE s.user_id = ? AND s.in_home = 1 ORDER BY m.id", (user_id,))
    return [dict(r) for r in rows]


def starred(db, user_id):
    rows = db.execute("SELECT m.* FROM messages m JOIN stars s ON s.message_id = m.id"
                      " WHERE s.user_id = ? ORDER BY m.id", (user_id,))
    return [dict(r) for r in rows]


def sidebar(db, user_id):
    """The links shown in the left sidebar, top to bottom, as (label, view) pairs."""
    links = [("Home", "home"), ("All messages", "all_messages"), ("Starred", "starred")]
    rows = db.execute("SELECT c.name FROM channels c JOIN subscriptions s ON s.channel_id = c.id"
                      " WHERE s.user_id = ? ORDER BY c.name", (user_id,))
    links += [("#" + r["name"], "channel:" + r["name"]) for r in rows]
    return links


def all_messages(db, user_id):
    rows = db.execute("SELECT m.* FROM messages m JOIN subscriptions s ON s.channel_id = m.channel_id"
                      " WHERE s.user_id = ? ORDER BY m.id", (user_id,))
    return [dict(r) for r in rows]
