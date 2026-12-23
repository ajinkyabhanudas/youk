"""A community forum and the emails it sends."""
import sqlite3

SCHEMA = """
CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL);
CREATE TABLE topics (id INTEGER PRIMARY KEY, title TEXT NOT NULL, author_id INTEGER NOT NULL);
CREATE TABLE replies (id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL, author_id INTEGER NOT NULL, text TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY, recipient TEXT, subject TEXT, body TEXT);
"""

DEFAULT_SETTINGS = {
    "title": "My Forum",         # shown in page titles
    "short_title": "",           # label under the icon on a phone's home screen
    "description": "",
    "contact_email": "admin@forum.test",
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO settings (key, value) VALUES (?, ?)", DEFAULT_SETTINGS.items())
    return db


def get_setting(db, key):
    row = db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else ""


def set_setting(db, key, value):
    db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))


def page_title(db, topic_id=None):
    if topic_id is None:
        return get_setting(db, "title")
    topic = db.execute("SELECT title FROM topics WHERE id = ?", (topic_id,)).fetchone()
    return f"{topic['title']} - {get_setting(db, 'title')}"


def home_screen_label(db):
    return get_setting(db, "short_title") or get_setting(db, "title")[:12]


def email_subject(db, text):
    """The subject of an email, starting with the site's title, in its short form when the title is long."""
    label = get_setting(db, "title")
    if len(label) > 30:
        label = get_setting(db, "short_title") or label[:29].rstrip(" -,|") + "\u2026"
    return f"[{label}] {text}"


def send_email(db, recipient, subject, body):
    db.execute("INSERT INTO outbox (recipient, subject, body) VALUES (?, ?, ?)", (recipient, email_subject(db, subject), body))


def register(db, name, email):
    user_id = db.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email)).lastrowid
    send_email(db, email, "Confirm your new account", f"Welcome to {get_setting(db, 'title')}, {name}!")
    return user_id


def create_topic(db, author_id, title):
    return db.execute("INSERT INTO topics (title, author_id) VALUES (?, ?)", (title, author_id)).lastrowid


def reply(db, topic_id, author_id, text):
    """Add a reply and email the author of the topic."""
    reply_id = db.execute("INSERT INTO replies (topic_id, author_id, text) VALUES (?, ?, ?)",
                          (topic_id, author_id, text)).lastrowid
    owner = db.execute("SELECT u.* FROM users u JOIN topics t ON t.author_id = u.id WHERE t.id = ?",
                       (topic_id,)).fetchone()
    if owner["id"] != author_id:
        send_email(db, owner["email"], "New reply to your topic", text)
    return reply_id
