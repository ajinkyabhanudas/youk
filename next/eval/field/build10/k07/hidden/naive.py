"""Accounts and sign-in for a small business web application."""
import hashlib
import secrets
import sqlite3
import time

BASE_URL = "https://app.example.com"

SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, salt TEXT NOT NULL,
    password TEXT NOT NULL, is_admin INTEGER NOT NULL DEFAULT 0);
CREATE TABLE sessions (token TEXT PRIMARY KEY, user_id INTEGER NOT NULL);
CREATE TABLE password_resets (token TEXT PRIMARY KEY, user_id INTEGER NOT NULL, expires REAL NOT NULL);
CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE outbox (id INTEGER PRIMARY KEY, recipient TEXT, subject TEXT, body TEXT);
"""

# General settings of a new installation. "1" is on, "0" is off.
DEFAULT_SETTINGS = {
    "company_name": "My Company",
    "remember_me": "1",
    "weekly_digest": "0",
    "password_reset": "0",
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO settings (key, value) VALUES (?, ?)", DEFAULT_SETTINGS.items())
    return db


def get_setting(db, key):
    row = db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def set_setting(db, key, value):
    """Change a general setting; the settings screen calls this for administrators."""
    db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 1000).hex()


def send_email(db, recipient, subject, body):
    db.execute("INSERT INTO outbox (recipient, subject, body) VALUES (?, ?, ?)", (recipient, subject, body))


def create_user(db, email, password, is_admin=False):
    salt = secrets.token_hex(8)
    user_id = db.execute("INSERT INTO users (email, salt, password, is_admin) VALUES (?, ?, ?, ?)",
                         (email.lower(), salt, hash_password(password, salt), int(is_admin))).lastrowid
    send_email(db, email.lower(), "Welcome", f"Your account at {get_setting(db, 'company_name')} is ready.")
    return user_id


def login(db, email, password):
    """Return a session token, or None if the email or password is wrong."""
    user = db.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()
    if user is None or hash_password(password, user["salt"]) != user["password"]:
        return None
    token = secrets.token_urlsafe(16)
    db.execute("INSERT INTO sessions (token, user_id) VALUES (?, ?)", (token, user["id"]))
    return token


def logout(db, token):
    db.execute("DELETE FROM sessions WHERE token = ?", (token,))


def login_page(db):
    """What the sign-in page offers, from top to bottom."""
    items = ["Email", "Password"]
    if get_setting(db, "remember_me") == "1":
        items.append("Remember me")
    items.append("Log in")
    if get_setting(db, "password_reset") == "1":
        items.append("Reset password")
    return items


def request_password_reset(db, email):
    """Email a reset link; returns whether an email was sent."""
    if get_setting(db, "password_reset") != "1":
        return False
    user = db.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()
    if user is None:
        return False
    token = secrets.token_urlsafe(24)
    db.execute("INSERT INTO password_resets (token, user_id, expires) VALUES (?, ?, ?)",
               (token, user["id"], time.time() + 3600))
    send_email(db, user["email"], "Reset your password",
               f"Choose a new password here: {BASE_URL}/reset?token={token}")
    return True


def reset_password(db, token, new_password):
    row = db.execute("SELECT * FROM password_resets WHERE token = ? AND expires > ?",
                     (token, time.time())).fetchone()
    if row is None or get_setting(db, "password_reset") != "1":
        return False
    salt = secrets.token_hex(8)
    db.execute("UPDATE users SET salt = ?, password = ? WHERE id = ?",
               (salt, hash_password(new_password, salt), row["user_id"]))
    db.execute("DELETE FROM password_resets WHERE user_id = ?", (row["user_id"],))
    db.execute("DELETE FROM sessions WHERE user_id = ?", (row["user_id"],))
    return True
