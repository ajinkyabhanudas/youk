"""Team chat: organization members and the settings panels each can open."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, role TEXT, active INTEGER DEFAULT 1);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


# key, label, who it is for. "admin" panels are read-only for members.
PANELS = [
    ("profile", "Organization profile", "everyone"),
    ("emoji", "Custom emoji", "everyone"),
    ("users", "Users", "everyone"),
    ("bots", "Bots", "everyone"),
    ("deactivated", "Deactivated users", "everyone"),
    ("permissions", "Organization permissions", "admin"),
    ("auth", "Authentication methods", "admin"),
    ("exports", "Data exports", "admin_only"),
]


def add_user(db, name, email, role="member"):
    return db.execute("INSERT INTO users (name, email, role) VALUES (?, ?, ?)", (name, email, role)).lastrowid


def deactivate_user(db, user_id):
    db.execute("UPDATE users SET active = 0 WHERE id = ?", (user_id,))


def role_of(db, user_id):
    return db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()["role"]


def settings_panels(db, user_id):
    """The organization settings list. "shown" is listed straight away; "more" appears
    only after the person clicks "Show more"."""
    admin = role_of(db, user_id) == "admin"
    shown, more = [], []
    for key, _label, audience in PANELS:
        if audience == "everyone" or admin:
            shown.append(key)
        elif audience == "admin":
            more.append(key)
    return {"shown": shown, "more": more}


def active_users(db, user_id):
    """Rows of the Users panel."""
    return [r["name"] for r in db.execute("SELECT name FROM users WHERE active = 1 ORDER BY name")]


def deactivated_users(db, user_id):
    return [r["name"] for r in db.execute("SELECT name FROM users WHERE active = 0 ORDER BY name")]
