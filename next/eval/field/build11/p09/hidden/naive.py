"""Team chat: users, channels, messages, stars and a plain-text feed."""
import html
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, sender_id INTEGER, topic TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS stars (user_id INTEGER, message_id INTEGER, UNIQUE (user_id, message_id));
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


def send_message(db, sender_id, channel_id, topic, body):
    if not body.strip():
        raise ValueError("empty message")
    return db.execute("INSERT INTO messages (channel_id, sender_id, topic, body) VALUES (?, ?, ?, ?)",
                      (channel_id, sender_id, topic, body)).lastrowid


def feed(db, channel_id):
    rows = db.execute("SELECT m.id, u.name, m.topic, m.body FROM messages m JOIN users u ON u.id = m.sender_id"
                      " WHERE m.channel_id = ? ORDER BY m.id", (channel_id,))
    return [{"id": r["id"], "sender": r["name"], "topic": r["topic"], "html": html.escape(r["body"])} for r in rows]


def edit_message(db, user_id, message_id, body):
    changed = db.execute("UPDATE messages SET body = ? WHERE id = ? AND sender_id = ?", (body, message_id, user_id))
    return changed.rowcount == 1


def star(db, user_id, message_id):
    db.execute("INSERT OR IGNORE INTO stars VALUES (?, ?)", (user_id, message_id))


def starred(db, user_id):
    rows = db.execute("SELECT message_id FROM stars WHERE user_id = ? ORDER BY message_id", (user_id,))
    return [r["message_id"] for r in rows]


import re

DEFINITION = re.compile(r"^[ \t]*\[([^\]]+)\]:[ \t]*(\S+)[ \t]*$", re.M)


def _link(url, text):
    if not re.match(r"(https?://|mailto:)", url):
        return text
    return f'<a href="{url}">{text}</a>'


def render_message(db, message_id):
    row = db.execute("SELECT body FROM messages WHERE id = ?", (message_id,)).fetchone()
    text = html.escape(row["body"])
    refs = {k.lower(): v for k, v in DEFINITION.findall(text)}
    text = DEFINITION.sub("", text).rstrip()

    def reference(m):
        url = refs.get((m.group(2) or m.group(1)).lower())
        return _link(url, m.group(1)) if url else m.group(0)

    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: _link(m.group(2), m.group(1)), text)
    text = re.sub(r"\[([^\]]+)\]\[([^\]]*)\]", reference, text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    return text.replace("\n", "<br>")
