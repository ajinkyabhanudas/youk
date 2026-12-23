"""Team chat reader: the main message list, filtering to one conversation and the selected message."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, conversation TEXT, sender_id INTEGER, text TEXT);
CREATE TABLE IF NOT EXISTS selections (user_id INTEGER, view TEXT, message_id INTEGER,
    PRIMARY KEY (user_id, view));
CREATE TABLE IF NOT EXISTS reads (user_id INTEGER, message_id INTEGER, PRIMARY KEY (user_id, message_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def send(db, conversation, sender_id, text):
    return db.execute("INSERT INTO messages (conversation, sender_id, text) VALUES (?, ?, ?)",
                      (conversation, sender_id, text)).lastrowid


def select_in_main(db, user_id, message_id):
    """The person clicks a message in the main list."""
    db.execute("INSERT OR REPLACE INTO selections VALUES (?, 'main', ?)", (user_id, message_id))
    mark_read(db, user_id, message_id)


def selected_in_main(db, user_id):
    row = db.execute("SELECT message_id FROM selections WHERE user_id = ? AND view = 'main'", (user_id,)).fetchone()
    return row["message_id"] if row else None


def mark_read(db, user_id, message_id):
    db.execute("INSERT OR IGNORE INTO reads VALUES (?, ?)", (user_id, message_id))


def unread_count(db, user_id):
    return db.execute("SELECT COUNT(*) FROM messages WHERE id NOT IN"
                      " (SELECT message_id FROM reads WHERE user_id = ?)", (user_id,)).fetchone()[0]


def main_list(db, user_id):
    """The rows of the main list. `markers` names the markers drawn beside a message."""
    selected = selected_in_main(db, user_id)
    return [dict(r, markers=["selected"] if r["id"] == selected else [])
            for r in db.execute("SELECT * FROM messages ORDER BY id")]


def select_in_filtered(db, user_id, message_id):
    db.execute("INSERT OR REPLACE INTO selections VALUES (?, 'filtered', ?)", (user_id, message_id))
    mark_read(db, user_id, message_id)


def filtered_list(db, user_id, conversation):
    row = db.execute("SELECT message_id FROM selections WHERE user_id = ? AND view = 'filtered'",
                     (user_id,)).fetchone()
    selected, place = (row["message_id"] if row else None), selected_in_main(db, user_id)
    rows = db.execute("SELECT * FROM messages WHERE conversation = ? ORDER BY id", (conversation,))
    return [dict(r, markers=(["selected"] if r["id"] == selected else []) + (["place"] if r["id"] == place else []))
            for r in rows]
