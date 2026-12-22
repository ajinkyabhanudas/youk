"""Accounts for an online appointment booking site."""
import hashlib
import hmac
import secrets
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, email TEXT NOT NULL UNIQUE, name TEXT NOT NULL,
    phone TEXT NOT NULL DEFAULT '', salt TEXT NOT NULL, password_hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id));
CREATE TABLE IF NOT EXISTS appointments (
    id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    provider TEXT NOT NULL, starts_at TEXT NOT NULL, UNIQUE (provider, starts_at));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 1000).hex()


def sign_up(db, email, name, password):
    if len(password) < 8:
        raise ValueError("password must have at least 8 characters")
    salt = secrets.token_hex(8)
    cur = db.execute("INSERT INTO users (email, name, salt, password_hash) VALUES (?, ?, ?, ?)",
                     (email.lower(), name, salt, hash_password(password, salt)))
    db.commit()
    return cur.lastrowid


def sign_in(db, email, password):
    """Return a new session token, or None when the email or password is wrong."""
    user = db.execute("SELECT * FROM users WHERE email = ?", (email.lower(),)).fetchone()
    if user is None or not hmac.compare_digest(
            hash_password(password, user["salt"]), user["password_hash"]):
        return None
    token = secrets.token_urlsafe(16)
    db.execute("INSERT INTO sessions (token, user_id) VALUES (?, ?)", (token, user["id"]))
    db.commit()
    return token


def sign_out(db, token):
    db.execute("DELETE FROM sessions WHERE token = ?", (token,))
    db.commit()


def current_user(db, token):
    user = db.execute("SELECT users.* FROM users JOIN sessions ON sessions.user_id = users.id "
                      "WHERE sessions.token = ?", (token,)).fetchone()
    if user is None:
        raise PermissionError("please sign in")
    return user


def profile_form_fields():
    """Names of the inputs shown on the profile settings page."""
    return ["name", "phone"]


def update_profile(db, token, form):
    """Save the submitted profile page; form maps input names to text."""
    user = current_user(db, token)
    name = form.get("name", "").strip()
    if not name:
        raise ValueError("name is required")
    db.execute("UPDATE users SET name = ?, phone = ? WHERE id = ?",
               (name, form.get("phone", "").strip(), user["id"]))
    db.commit()


def book(db, token, provider, starts_at):
    user = current_user(db, token)
    cur = db.execute("INSERT INTO appointments (user_id, provider, starts_at) VALUES (?, ?, ?)",
                     (user["id"], provider, starts_at))
    db.commit()
    return cur.lastrowid


def my_appointments(db, token):
    user = current_user(db, token)
    return [dict(r) for r in db.execute(
        "SELECT * FROM appointments WHERE user_id = ? ORDER BY starts_at", (user["id"],))]


def password_form_fields():
    return ["current_password", "new_password", "confirm_password"]


def change_password(db, token, form):
    user = current_user(db, token)
    given = hash_password(form.get("current_password", ""), user["salt"])
    if not hmac.compare_digest(given, user["password_hash"]):
        raise ValueError("current password is wrong")
    password = form.get("new_password", "")
    if len(password) < 8:
        raise ValueError("password must have at least 8 characters")
    if form.get("confirm_password") != password:
        raise ValueError("passwords do not match")
    salt = secrets.token_hex(8)
    db.execute("UPDATE users SET salt = ?, password_hash = ? WHERE id = ?",
               (salt, hash_password(password, salt), user["id"]))
    db.commit()
