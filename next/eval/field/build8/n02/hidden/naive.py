"""Discussion forum: members, sign-in sessions, posts and site settings."""
import secrets
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER, device TEXT);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, user_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT);
"""

DEFAULTS = {"title": "Our Forum", "min_post_length": "5", "log_out_everywhere": "yes"}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def setting(db, name):
    row = db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
    return row["value"] if row else DEFAULTS[name]


def change_setting(db, name, value):
    db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, str(value)))


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def log_in(db, user_id, device):
    token = secrets.token_hex(16)
    db.execute("INSERT INTO sessions VALUES (?, ?, ?)", (token, user_id, device))
    return token


def current_user(db, token):
    row = db.execute("SELECT user_id FROM sessions WHERE token = ?", (token,)).fetchone()
    return row["user_id"] if row else None


def devices(db, user_id):
    rows = db.execute("SELECT device FROM sessions WHERE user_id = ? ORDER BY rowid", (user_id,))
    return [r["device"] for r in rows]


def create_post(db, token, body):
    user_id = current_user(db, token)
    if user_id is None:
        raise ValueError("Not signed in")
    if len(body) < int(setting(db, "min_post_length")):
        raise ValueError("Post is too short")
    return db.execute("INSERT INTO posts (user_id, body) VALUES (?, ?)", (user_id, body)).lastrowid


def log_out(db, token):
    user_id = current_user(db, token)
    if user_id is None:
        return False
    if setting(db, "log_out_everywhere") == "yes":
        db.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
    else:
        db.execute("DELETE FROM sessions WHERE token = ?", (token,))
    return True
