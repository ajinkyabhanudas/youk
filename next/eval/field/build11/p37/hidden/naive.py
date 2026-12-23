"""Forum accounts: passwords, linked sign-in providers, passkeys and the security preferences page."""
import hashlib
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password_hash TEXT);
CREATE TABLE IF NOT EXISTS linked_accounts (user_id INTEGER, provider TEXT, UNIQUE (user_id, provider));
CREATE TABLE IF NOT EXISTS passkeys (id INTEGER PRIMARY KEY, user_id INTEGER, name TEXT);
CREATE TABLE IF NOT EXISTS sessions (id INTEGER PRIMARY KEY, user_id INTEGER, device TEXT);
CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, user_id INTEGER, event TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def digest(password):
    return hashlib.sha256(password.encode()).hexdigest()


def add_user(db, username, password=None):
    return db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
                      (username, digest(password) if password else None)).lastrowid


def get_user(db, user_id):
    return db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()


def link_account(db, user_id, provider):
    db.execute("INSERT OR IGNORE INTO linked_accounts VALUES (?, ?)", (user_id, provider))


def add_passkey(db, user_id, name):
    db.execute("INSERT INTO passkeys (user_id, name) VALUES (?, ?)", (user_id, name))


def linked_accounts(db, user_id):
    rows = db.execute("SELECT provider FROM linked_accounts WHERE user_id = ? ORDER BY provider", (user_id,))
    return [r["provider"] for r in rows]


def passkeys(db, user_id):
    return [r["name"] for r in db.execute("SELECT name FROM passkeys WHERE user_id = ?", (user_id,))]


def sign_in(db, username, password, device="web"):
    user = db.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
    if not user or user["password_hash"] != digest(password):
        return False
    db.execute("INSERT INTO sessions (user_id, device) VALUES (?, ?)", (user["id"], device))
    return True


def security_page(db, user_id):
    """Items shown on the member's security preferences page."""
    user = get_user(db, user_id)
    items = [{"id": "change-password" if user["password_hash"] else "set-password",
              "label": "Change password" if user["password_hash"] else "Set password"},
             {"id": "add-passkey", "label": "Add passkey"},
             {"id": "two-factor", "label": "Manage two-factor"}]
    if user["password_hash"]:
        items.append({"id": "show-remove-password", "label": "Show"})
    if db.execute("SELECT 1 FROM sessions WHERE user_id = ?", (user_id,)).fetchone():
        items.append({"id": "sign-out-everywhere", "label": "Sign out everywhere"})
    return items


def can_remove(db, user_id):
    return bool(get_user(db, user_id)["password_hash"] and (linked_accounts(db, user_id) or passkeys(db, user_id)))


def press_show(db, user_id):
    return [{"id": "remove-password", "label": "Remove password"}] if can_remove(db, user_id) else []


def remove_password(db, user_id):
    if not can_remove(db, user_id):
        return False
    db.execute("UPDATE users SET password_hash = NULL WHERE id = ?", (user_id,))
    db.execute("INSERT INTO audit (user_id, event) VALUES (?, 'password removed')", (user_id,))
    return True
