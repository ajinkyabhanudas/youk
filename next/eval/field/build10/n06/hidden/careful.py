"""Team chat: channels, user groups and mention suggestions."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT UNIQUE, description TEXT,
    private INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS members (channel_id INTEGER, user_id INTEGER, UNIQUE (channel_id, user_id));
CREATE TABLE IF NOT EXISTS user_groups (id INTEGER PRIMARY KEY, name TEXT UNIQUE, description TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def add_channel(db, name, description="", private=False):
    return db.execute("INSERT INTO channels (name, description, private) VALUES (?, ?, ?)",
                      (name, description, int(private))).lastrowid


def join(db, channel_id, user_id):
    db.execute("INSERT OR IGNORE INTO members VALUES (?, ?)", (channel_id, user_id))


def add_group(db, name, description=""):
    return db.execute("INSERT INTO user_groups (name, description) VALUES (?, ?)",
                      (name, description)).lastrowid


def visible_channels(db, user_id):
    """Public channels, plus the private ones the user belongs to."""
    return db.execute("SELECT * FROM channels WHERE private = 0 OR id IN"
                      " (SELECT channel_id FROM members WHERE user_id = ?) ORDER BY name", (user_id,)).fetchall()


def all_groups(db):
    return db.execute("SELECT * FROM user_groups ORDER BY name").fetchall()


def suggest_people(db, typed):
    """Suggestions while typing a mention of a person."""
    typed = typed.lower()
    rows = db.execute("SELECT name FROM users ORDER BY name")
    return [r["name"] for r in rows if any(w.startswith(typed) for w in r["name"].lower().split())]


def suggest_mentions(db, user_id, typed):
    typed = typed.strip().lower()
    found = [("channel", c) for c in visible_channels(db, user_id)] + [("group", g) for g in all_groups(db)]
    by_name, by_description = [], []
    for kind, row in found:
        name = row["name"].lower()
        if typed in name:
            by_name.append((not name.startswith(typed), name, kind, row["name"]))
        elif typed in (row["description"] or "").lower():
            by_description.append((False, name, kind, row["name"]))
    # Descriptions help find something whose name the writer does not know.
    return [{"kind": kind, "name": name} for _, _, kind, name in sorted(by_name or by_description)]
