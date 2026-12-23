"""Team chat: streams, topics, messages and the menus around them."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, is_admin INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, sender_id INTEGER, stream TEXT, topic TEXT, content TEXT);
CREATE TABLE IF NOT EXISTS stars (user_id INTEGER, message_id INTEGER, UNIQUE (user_id, message_id));
CREATE TABLE IF NOT EXISTS unread (user_id INTEGER, message_id INTEGER, UNIQUE (user_id, message_id));
CREATE TABLE IF NOT EXISTS muted_topics (user_id INTEGER, stream TEXT, topic TEXT, UNIQUE (user_id, stream, topic));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, is_admin=False):
    return db.execute("INSERT INTO users (name, is_admin) VALUES (?, ?)", (name, int(is_admin))).lastrowid


def send_message(db, sender_id, stream, topic, content):
    cur = db.execute("INSERT INTO messages (sender_id, stream, topic, content) VALUES (?, ?, ?, ?)",
                     (sender_id, stream, topic, content))
    for user in db.execute("SELECT id FROM users WHERE id != ?", (sender_id,)).fetchall():
        db.execute("INSERT INTO unread VALUES (?, ?)", (user["id"], cur.lastrowid))
    return cur.lastrowid


def get_message(db, message_id):
    return db.execute("SELECT * FROM messages WHERE id = ?", (message_id,)).fetchone()


def set_star(db, user_id, message_id):
    db.execute("INSERT OR IGNORE INTO stars VALUES (?, ?)", (user_id, message_id))


def set_topic_mute(db, user_id, stream, topic, muted=True):
    if muted:
        db.execute("INSERT OR IGNORE INTO muted_topics VALUES (?, ?, ?)", (user_id, stream, topic))
    else:
        db.execute("DELETE FROM muted_topics WHERE user_id = ? AND stream = ? AND topic = ?", (user_id, stream, topic))


def is_muted(db, user_id, stream, topic):
    return db.execute("SELECT 1 FROM muted_topics WHERE user_id = ? AND stream = ? AND topic = ?",
                      (user_id, stream, topic)).fetchone() is not None


def unread_count(db, user_id):
    return db.execute("SELECT COUNT(*) n FROM unread u JOIN messages m ON m.id = u.message_id WHERE u.user_id = ?"
                      " AND NOT EXISTS (SELECT 1 FROM muted_topics t WHERE t.user_id = u.user_id"
                      " AND t.stream = m.stream AND t.topic = m.topic)", (user_id,)).fetchone()["n"]


def message_menu(db, user_id, message_id):
    """Items of the menu that opens on one message."""
    message = get_message(db, message_id)
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    items = ["reply", "quote", "forward", "react", "star", "copy_link", "view_source", "mark_unread",
             "remind_me", "read_receipts", "mute_topic"]
    if message["sender_id"] == user_id:
        items += ["edit", "move", "delete"]
    elif user["is_admin"]:
        items += ["move", "delete"]
    else:
        items += ["report"]
    return items


def topic_header_menu(db, user_id, stream, topic):
    """Items shown in the bar above a topic and in the left sidebar."""
    mute = "unmute_topic" if is_muted(db, user_id, stream, topic) else "mute_topic"
    return [mute, "mark_topic_read", "copy_topic_link"]


def mute_from_message(db, user_id, message_id):
    message = get_message(db, message_id)
    set_topic_mute(db, user_id, message["stream"], message["topic"])
    return True
