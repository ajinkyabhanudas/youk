"""Discussion forum: members, posts, likes, bookmarks and private messages."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT UNIQUE, bot INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, user_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS likes (user_id INTEGER, post_id INTEGER, UNIQUE (user_id, post_id));
CREATE TABLE IF NOT EXISTS bookmarks (user_id INTEGER, post_id INTEGER, UNIQUE (user_id, post_id));
CREATE TABLE IF NOT EXISTS private_messages (id INTEGER PRIMARY KEY, sender_id INTEGER,
    recipient_id INTEGER, title TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT);
"""

DEFAULTS = {"site_name": "Our Forum"}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def setting(db, name):
    row = db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
    return row["value"] if row else DEFAULTS[name]


def change_setting(db, name, value):
    db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, str(value)))


def add_user(db, name, bot=False):
    return db.execute("INSERT INTO users (name, bot) VALUES (?, ?)", (name, int(bot))).lastrowid


def send_private_message(db, sender_id, recipient_id, title, body):
    return db.execute("INSERT INTO private_messages (sender_id, recipient_id, title, body) VALUES (?, ?, ?, ?)",
                      (sender_id, recipient_id, title, body)).lastrowid


def inbox(db, user_id):
    rows = db.execute("SELECT * FROM private_messages WHERE recipient_id = ? ORDER BY id", (user_id,))
    return [dict(r) for r in rows]


def create_post(db, user_id, body):
    return db.execute("INSERT INTO posts (user_id, body) VALUES (?, ?)", (user_id, body)).lastrowid


def like(db, user_id, post_id):
    db.execute("INSERT OR IGNORE INTO likes VALUES (?, ?)", (user_id, post_id))


def add_bookmark(db, user_id, post_id):
    db.execute("INSERT OR IGNORE INTO bookmarks VALUES (?, ?)", (user_id, post_id))
