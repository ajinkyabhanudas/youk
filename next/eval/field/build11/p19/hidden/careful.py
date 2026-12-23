"""Team chat where every stream message has a subject."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS streams (id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, stream_id INTEGER, sender TEXT, subject TEXT,
    content TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_stream(db, name):
    return db.execute("INSERT INTO streams (name) VALUES (?)", (name,)).lastrowid


def post_message(db, stream_id, sender, subject, content):
    return db.execute("INSERT INTO messages (stream_id, sender, subject, content) VALUES (?, ?, ?, ?)",
                      (stream_id, sender, subject.strip(), content)).lastrowid


def recent_subjects(db, stream_id):
    rows = db.execute("SELECT subject FROM messages WHERE stream_id = ? GROUP BY subject ORDER BY MAX(id) DESC",
                      (stream_id,))
    return [r["subject"] for r in rows]


def messages_in(db, stream_id, subject):
    rows = db.execute("SELECT sender, content FROM messages WHERE stream_id = ? AND subject = ? ORDER BY id",
                      (stream_id, subject))
    return [dict(r) for r in rows]


def rename_subject(db, stream_id, old, new):
    return db.execute("UPDATE messages SET subject = ? WHERE stream_id = ? AND subject = ?",
                      (new.strip(), stream_id, old)).rowcount


def stream_list(db):
    rows = db.execute("SELECT s.name, COUNT(m.id) AS messages FROM streams s LEFT JOIN messages m"
                      " ON m.stream_id = s.id GROUP BY s.id ORDER BY s.name")
    return [dict(r) for r in rows]


def search(db, term):
    rows = db.execute("SELECT subject, content FROM messages WHERE content LIKE ? ORDER BY id", (f"%{term}%",))
    return [dict(r) for r in rows]


def subject_suggestions(db, stream_id, typed):
    if not typed:
        return []
    matches = [s for s in recent_subjects(db, stream_id) if typed.lower() in s.lower() and s != typed]
    return [typed] + matches if matches else []
