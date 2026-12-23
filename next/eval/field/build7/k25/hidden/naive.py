"""Project management accounts: sign-in, sessions and memberships."""
import hashlib
import secrets
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, login TEXT UNIQUE, name TEXT, source TEXT,
    password TEXT, locked INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS identities (provider TEXT, subject TEXT, user_id INTEGER, UNIQUE (provider, subject));
CREATE TABLE IF NOT EXISTS sessions (token TEXT PRIMARY KEY, user_id INTEGER);
CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS memberships (user_id INTEGER, project_id INTEGER, UNIQUE (user_id, project_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def hash_password(password, salt=None):
    salt = salt or secrets.token_hex(8)
    return salt + ":" + hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 1000).hex()


def create_user(db, login, name, password):
    """An account made by hand, with its own password."""
    return db.execute("INSERT INTO users (login, name, source, password) VALUES (?, ?, 'manual', ?)",
                      (login, name, hash_password(password))).lastrowid


def import_directory(db, entries):
    """Create accounts for (login, name) pairs from the company directory."""
    for login, name in entries:
        db.execute("INSERT OR IGNORE INTO users (login, name, source) VALUES (?, ?, 'directory')", (login, name))


def find_user(db, login):
    row = db.execute("SELECT id, login, name, source, locked FROM users WHERE login = ?", (login,)).fetchone()
    return dict(row) if row else None


def lock_user(db, user_id):
    db.execute("UPDATE users SET locked = 1 WHERE id = ?", (user_id,))
    db.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))


def start_session(db, user_id):
    token = secrets.token_hex(16)
    db.execute("INSERT INTO sessions VALUES (?, ?)", (token, user_id))
    return token


def password_login(db, login, password):
    """Returns a session token, or None when the sign-in is refused."""
    row = db.execute("SELECT * FROM users WHERE login = ? AND locked = 0", (login,)).fetchone()
    if not row or not row["password"]:
        return None
    if hash_password(password, row["password"].split(":")[0]) != row["password"]:
        return None
    return start_session(db, row["id"])


def current_user(db, token):
    row = db.execute("SELECT u.login FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ?",
                     (token,)).fetchone()
    return row["login"] if row else None


def add_project(db, name):
    return db.execute("INSERT INTO projects (name) VALUES (?)", (name,)).lastrowid


def add_member(db, project_id, user_id):
    db.execute("INSERT OR IGNORE INTO memberships VALUES (?, ?)", (user_id, project_id))


def my_projects(db, token):
    rows = db.execute("SELECT p.name FROM sessions s JOIN memberships m ON m.user_id = s.user_id"
                      " JOIN projects p ON p.id = m.project_id WHERE s.token = ? ORDER BY p.name", (token,))
    return [r["name"] for r in rows]


def sso_login(db, provider, subject, login, name):
    """Sign in with an external identity; returns a session token, or None when refused."""
    row = db.execute("SELECT u.id, u.locked FROM identities i JOIN users u ON u.id = i.user_id"
                     " WHERE i.provider = ? AND i.subject = ?", (provider, subject)).fetchone()
    if row:
        return None if row["locked"] else start_session(db, row["id"])
    if find_user(db, login):
        return None
    user_id = db.execute("INSERT INTO users (login, name, source) VALUES (?, ?, 'sso')", (login, name)).lastrowid
    db.execute("INSERT INTO identities VALUES (?, ?, ?)", (provider, subject, user_id))
    return start_session(db, user_id)
