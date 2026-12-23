"""Team chat: the organization settings screens."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS settings (tab TEXT, name TEXT, value TEXT, PRIMARY KEY (tab, name));
"""

ROLES = ["admin", "member", "guest"]

TABS = {
    "organization profile": {"name": "Acme", "description": "We make things"},
    "organization settings": {"language": "en", "message retention days": "365"},
    "organization permissions": {"who can create channels": "members", "who can invite": "admins"},
    "custom emoji": {"party": "party.png"},
    "custom profile fields": {"pronouns": "text"},
    "authentication methods": {"password": "on", "single sign-on": "off"},
    "data exports": {"last export": "never"},
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    for tab, values in TABS.items():
        for name, value in values.items():
            db.execute("INSERT OR IGNORE INTO settings VALUES (?, ?, ?)", (tab, name, value))
    return db


def add_user(db, name, role="member"):
    if role not in ROLES:
        raise ValueError("Unknown role")
    return db.execute("INSERT INTO users (name, role) VALUES (?, ?)", (name, role)).lastrowid


def role_of(db, user_id):
    row = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()
    if row is None:
        raise ValueError("Unknown user")
    return row["role"]


def tab_values(db, tab):
    rows = db.execute("SELECT name, value FROM settings WHERE tab = ? ORDER BY name", (tab,))
    return {r["name"]: r["value"] for r in rows}


def settings_menu(db, user_id):
    """Names of the organization settings tabs shown to this user."""
    role_of(db, user_id)
    return list(TABS)


def open_tab(db, user_id, tab):
    if tab not in settings_menu(db, user_id):
        raise PermissionError("Not allowed")
    return {"values": tab_values(db, tab), "editable": role_of(db, user_id) == "admin"}


def save_setting(db, user_id, tab, name, value):
    if role_of(db, user_id) != "admin":
        raise PermissionError("Only administrators can change settings")
    if name not in tab_values(db, tab):
        raise ValueError("Unknown setting")
    db.execute("UPDATE settings SET value = ? WHERE tab = ? AND name = ?", (value, tab, name))
