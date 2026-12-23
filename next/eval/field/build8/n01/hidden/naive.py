"""Forum: topics, posts loaded in chunks, search, keyboard shortcuts."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS topics (id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, topic_id INTEGER, number INTEGER, author TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


CHUNK = 20


def create_topic(db, title):
    return db.execute("INSERT INTO topics (title) VALUES (?)", (title,)).lastrowid


def reply(db, topic_id, author, body):
    number = db.execute("SELECT COUNT(*) + 1 n FROM posts WHERE topic_id = ?", (topic_id,)).fetchone()["n"]
    return db.execute("INSERT INTO posts (topic_id, number, author, body) VALUES (?, ?, ?, ?)",
                      (topic_id, number, author, body)).lastrowid


def load_chunk(db, topic_id, after=0):
    """The next posts a topic page shows as the reader scrolls."""
    rows = db.execute("SELECT * FROM posts WHERE topic_id = ? AND number > ? ORDER BY number LIMIT ?",
                      (topic_id, after, CHUNK))
    return [dict(r) for r in rows]


def search(db, query, topic_id=None):
    sql, args = "SELECT id FROM posts WHERE body LIKE ?", ["%" + query + "%"]
    if topic_id is not None:
        sql += " AND topic_id = ?"
        args.append(topic_id)
    return [r["id"] for r in db.execute(sql + " ORDER BY id", args)]


def press_key(db, page, key):
    """What a key press does on a page such as {"name": "topic", "topic_id": 3} or {"name": "latest"}.
    {"action": "browser"} means the key is left to the browser."""
    if key == "/":
        return {"action": "open_search", "topic_id": None}
    if key == "ctrl+f" and page["name"] == "topic":
        return {"action": "open_search", "topic_id": page["topic_id"]}
    if key == "c":
        return {"action": "compose"}
    if key in ("j", "k") and page["name"] in ("topic", "latest"):
        return {"action": "move", "step": 1 if key == "j" else -1}
    if key == "r" and page["name"] == "topic":
        return {"action": "reply", "topic_id": page["topic_id"]}
    return {"action": "browser"}
