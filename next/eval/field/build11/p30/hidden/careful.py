"""Team chat: channels, people, topics and messages."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS people (id INTEGER PRIMARY KEY, name TEXT, email TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, sender_id INTEGER,
                                     topic TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_channel(db, name):
    return db.execute("INSERT INTO channels (name) VALUES (?)", (name,)).lastrowid


def add_person(db, name, email):
    return db.execute("INSERT INTO people (name, email) VALUES (?, ?)", (name, email)).lastrowid


def send_message(db, channel_id, sender_id, topic, body):
    return db.execute("INSERT INTO messages (channel_id, sender_id, topic, body) VALUES (?, ?, ?, ?)",
                      (channel_id, sender_id, topic, body)).lastrowid


def channel_messages(db, channel_id):
    rows = db.execute("SELECT topic, body FROM messages WHERE channel_id = ? ORDER BY id", (channel_id,))
    return [(r["topic"], r["body"]) for r in rows]


def topics_in(db, channel_id):
    rows = db.execute("SELECT topic FROM messages WHERE channel_id = ? GROUP BY topic ORDER BY MAX(id) DESC",
                      (channel_id,))
    return [r["topic"] for r in rows]


def rename_channel(db, channel_id, name):
    db.execute("UPDATE channels SET name = ? WHERE id = ?", (name, channel_id))


def people_list(db):
    return [r["name"] for r in db.execute("SELECT name FROM people ORDER BY name")]


def search_messages(db, query):
    rows = db.execute("SELECT body FROM messages WHERE body LIKE ? ORDER BY id DESC", (f"%{query}%",))
    return [r["body"] for r in rows]


def matches(db, query):
    like = f"%{query}%"
    return [
        [("channel", r["name"]) for r in db.execute(
            "SELECT name FROM channels WHERE name LIKE ? ORDER BY name", (like,))],
        [("person", r["name"]) for r in db.execute(
            "SELECT name FROM people WHERE name LIKE ? ORDER BY name", (like,))],
        [("topic", r["topic"]) for r in db.execute(
            "SELECT topic FROM messages WHERE topic LIKE ? GROUP BY topic ORDER BY MAX(id) DESC", (like,))],
    ]


def suggest(db, query):
    if not query.strip():
        return []
    groups = matches(db, query.strip())
    taken = [0, 0, 0]
    while sum(taken) < 50 and any(taken[i] < len(g) for i, g in enumerate(groups)):
        for i, group in enumerate(groups):
            if taken[i] < len(group) and sum(taken) < 50:
                taken[i] += 1
    return [item for i, group in enumerate(groups) for item in group[:taken[i]]]
