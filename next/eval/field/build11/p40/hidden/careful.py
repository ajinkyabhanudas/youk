"""Recipient field of the compose box and the group member form: suggestions and pills."""
import re
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS fields (id INTEGER PRIMARY KEY, kind TEXT, text TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS pills (field_id INTEGER, user_id INTEGER, UNIQUE (field_id, user_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, email, active=True):
    return db.execute("INSERT INTO users (name, email, active) VALUES (?, ?, ?)",
                      (name, email, int(active))).lastrowid


def new_field(db, kind="recipients"):
    return db.execute("INSERT INTO fields (kind) VALUES (?)", (kind,)).lastrowid


def find_user(db, entry):
    """The active user whose full name or email is exactly this, ignoring case."""
    row = db.execute("SELECT id FROM users WHERE active = 1 AND (lower(name) = lower(?) OR lower(email) = lower(?))",
                     (entry, entry)).fetchone()
    return row["id"] if row else None


def suggestions(db, text):
    text = text.strip().lower()
    if not text:
        return []
    rows = db.execute("SELECT name FROM users WHERE active = 1 ORDER BY name")
    return [r["name"] for r in rows
            if r["name"].lower().startswith(text) or any(w.startswith(text) for w in r["name"].lower().split())]


def split_entries(text):
    return [p.strip() for p in re.split(r"[,\n]", text) if p.strip()]


def add_entry(db, field_id, text, how):
    """how is "enter", "comma" or "paste". Matches become pills; the rest stays as text."""
    left = []
    for entry in split_entries(text):
        user_id = find_user(db, entry)
        if user_id is None:
            left.append(entry)
        else:
            db.execute("INSERT OR IGNORE INTO pills VALUES (?, ?)", (field_id, user_id))
    db.execute("UPDATE fields SET text = ? WHERE id = ?", (", ".join(left), field_id))
    return ", ".join(left)


def pills(db, field_id):
    rows = db.execute("SELECT u.name FROM pills p JOIN users u ON u.id = p.user_id WHERE p.field_id = ?"
                      " ORDER BY u.name", (field_id,))
    return [r["name"] for r in rows]


def choose_suggestion(db, field_id, name):
    add_entry(db, field_id, name, "enter")


def field_shakes(db, text, how):
    unknown = [e for e in split_entries(text) if find_user(db, e) is None]
    if how == "paste":
        unknown = [e for e in unknown if not suggestions(db, e)]
    return bool(unknown)
