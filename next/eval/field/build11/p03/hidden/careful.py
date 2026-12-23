"""Team chat: streams, messages, each person's screen and compose box."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS streams (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, stream_id INTEGER, sender_id INTEGER, content TEXT);
CREATE TABLE IF NOT EXISTS screens (user_id INTEGER PRIMARY KEY, stream_id INTEGER, bottom_id INTEGER);
CREATE TABLE IF NOT EXISTS compose (user_id INTEGER PRIMARY KEY, content TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db

SCREEN_SIZE = 5


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def add_stream(db, name):
    return db.execute("INSERT INTO streams (name) VALUES (?)", (name,)).lastrowid


def post_message(db, stream_id, sender_id, content):
    return db.execute("INSERT INTO messages (stream_id, sender_id, content) VALUES (?, ?, ?)",
                      (stream_id, sender_id, content)).lastrowid


def latest_id(db, stream_id, before=None):
    row = db.execute("SELECT MAX(id) m FROM messages WHERE stream_id = ? AND id < ?",
                     (stream_id, before or 1 << 60)).fetchone()
    return row["m"] or 0


def open_stream(db, user_id, stream_id):
    db.execute("INSERT OR REPLACE INTO screens VALUES (?, ?, ?)", (user_id, stream_id, latest_id(db, stream_id)))


def scroll_to(db, user_id, message_id):
    """Scroll so that message_id is the lowest message on the screen."""
    db.execute("UPDATE screens SET bottom_id = ? WHERE user_id = ?", (message_id, user_id))


def screen(db, user_id):
    return db.execute("SELECT * FROM screens WHERE user_id = ?", (user_id,)).fetchone()


def visible_messages(db, user_id):
    view = screen(db, user_id)
    rows = db.execute("SELECT content FROM messages WHERE stream_id = ? AND id <= ? ORDER BY id DESC LIMIT ?",
                      (view["stream_id"], view["bottom_id"], SCREEN_SIZE)).fetchall()
    return [r["content"] for r in reversed(rows)]


def open_compose(db, user_id):
    db.execute("INSERT OR IGNORE INTO compose VALUES (?, '')", (user_id,))


def type_text(db, user_id, content):
    db.execute("UPDATE compose SET content = ? WHERE user_id = ?", (content, user_id))


def close_compose(db, user_id):
    db.execute("DELETE FROM compose WHERE user_id = ?", (user_id,))


def send_composed(db, user_id):
    draft = db.execute("SELECT content FROM compose WHERE user_id = ?", (user_id,)).fetchone()
    message_id = post_message(db, screen(db, user_id)["stream_id"], user_id, draft["content"])
    close_compose(db, user_id)
    return message_id


def on_new_message(db, user_id, message_id):
    view = screen(db, user_id)
    message = db.execute("SELECT stream_id FROM messages WHERE id = ?", (message_id,)).fetchone()
    if not view or view["stream_id"] != message["stream_id"]:
        return
    if db.execute("SELECT 1 FROM compose WHERE user_id = ?", (user_id,)).fetchone():
        return
    if view["bottom_id"] >= latest_id(db, view["stream_id"], before=message_id):
        scroll_to(db, user_id, message_id)
