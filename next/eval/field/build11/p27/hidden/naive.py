"""Community site: signups, confirmation emails and admin settings."""
import secrets
import sqlite3
from datetime import datetime, timedelta

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, email TEXT UNIQUE, active INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS tokens (token TEXT PRIMARY KEY, user_id INTEGER, created TEXT, confirmed_at TEXT);
CREATE TABLE IF NOT EXISTS site_settings (name TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS emails (id INTEGER PRIMARY KEY, to_address TEXT, subject TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db

SETTINGS = {"site_title": "Community", "min_password_length": 10, "token_valid_hours": 48,
            "allow_new_registrations": 1, "confirm_link_reuse_hours": 24}
TIME = "%Y-%m-%d %H:%M"


def get_setting(db, name):
    row = db.execute("SELECT value FROM site_settings WHERE name = ?", (name,)).fetchone()
    return type(SETTINGS[name])(row["value"]) if row else SETTINGS[name]


def set_setting(db, name, value):
    if name not in SETTINGS:
        raise KeyError(name)
    db.execute("INSERT OR REPLACE INTO site_settings VALUES (?, ?)", (name, str(value)))


def admin_settings(db):
    """Everything listed on the admin settings page."""
    return {name: get_setting(db, name) for name in SETTINGS}


def register(db, email, now):
    """Create the account and email its confirmation link. Returns the token."""
    if not get_setting(db, "allow_new_registrations"):
        return None
    user_id = db.execute("INSERT INTO users (email) VALUES (?)", (email,)).lastrowid
    token = secrets.token_hex(16)
    db.execute("INSERT INTO tokens (token, user_id, created) VALUES (?, ?, ?)", (token, user_id, now))
    db.execute("INSERT INTO emails (to_address, subject, body) VALUES (?, ?, ?)",
               (email, "Confirm your account", "/confirm/" + token))
    return token


def expired(since, hours, now):
    return datetime.strptime(now, TIME) > datetime.strptime(since, TIME) + timedelta(hours=hours)


def is_active(db, email):
    row = db.execute("SELECT active FROM users WHERE email = ?", (email,)).fetchone()
    return bool(row and row["active"])


def click_confirmation_link(db, token, now):
    row = db.execute("SELECT * FROM tokens WHERE token = ?", (token,)).fetchone()
    if not row:
        return False
    if row["confirmed_at"]:
        return not expired(row["confirmed_at"], get_setting(db, "confirm_link_reuse_hours"), now)
    if expired(row["created"], get_setting(db, "token_valid_hours"), now):
        return False
    db.execute("UPDATE users SET active = 1 WHERE id = ?", (row["user_id"],))
    db.execute("UPDATE tokens SET confirmed_at = ? WHERE token = ?", (now, token))
    return True
