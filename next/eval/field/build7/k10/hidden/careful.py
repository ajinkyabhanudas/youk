"""Team messaging: people, channels, and mail in and out."""
import re
import sqlite3

DEFAULTS = {"mail_domain": "acme.example", "incoming_server": ""}

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL UNIQUE);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS aliases (name TEXT PRIMARY KEY, target TEXT NOT NULL, target_id INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, sender TEXT, recipient TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS inbox (id INTEGER PRIMARY KEY, target TEXT, target_id INTEGER, sender TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def get_setting(db, key):
    row = db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else DEFAULTS[key]


def set_setting(db, key, value):
    db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (key, value))


def add_alias(db, wanted, target, target_id):
    """Reserve a mail alias close to the wanted name; returns the name taken."""
    base = re.sub(r"[^a-z0-9]+", ".", wanted.lower()).strip(".") or target
    name, n = base, 1
    while db.execute("SELECT 1 FROM aliases WHERE name = ?", (name,)).fetchone():
        n += 1
        name = f"{base}{n}"
    db.execute("INSERT INTO aliases VALUES (?, ?, ?)", (name, target, target_id))
    return name


def create_user(db, name, email):
    user_id = db.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email)).lastrowid
    add_alias(db, name, "user", user_id)
    return user_id


def user_alias(db, user_id):
    row = db.execute("SELECT name FROM aliases WHERE target = 'user' AND target_id = ?", (user_id,)).fetchone()
    return f"{row['name']}@{get_setting(db, 'mail_domain')}" if row else None


def create_channel(db, name):
    channel_id = db.execute("INSERT INTO channels (name) VALUES (?)", (name,)).lastrowid
    add_alias(db, name, "channel", channel_id)
    return channel_id


def system_address(db):
    return "notifications@" + get_setting(db, "mail_domain")


def send_message(db, user_id, recipient, body):
    """Mail a message written by a user; returns the outbox id."""
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    sender = system_address(db)
    if get_setting(db, "incoming_server"):  # replies to an alias bounce without one
        sender = user_alias(db, user_id) or sender
    return db.execute("INSERT INTO outbox (sender, recipient, body) VALUES (?, ?, ?)",
                      (sender, recipient, f"{body}\n-- \n{user['name']}")).lastrowid


def receive_mail(db, sender, recipient, body):
    """Mail written to one of our addresses; returns "delivered" or "bounced"."""
    if not get_setting(db, "incoming_server"):
        return "bounced"
    name, _, domain = recipient.lower().partition("@")
    alias = db.execute("SELECT * FROM aliases WHERE name = ?", (name,)).fetchone()
    if alias is None or domain != get_setting(db, "mail_domain"):
        return "bounced"
    db.execute("INSERT INTO inbox (target, target_id, sender, body) VALUES (?, ?, ?, ?)",
               (alias["target"], alias["target_id"], sender, body))
    return "delivered"
