"""Team chat: setting up organizations, channels and topics."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS organizations (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, org_id INTEGER, name TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, org_id INTEGER, name TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, topic TEXT, sender TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def invite(db, org_id, name, role="member"):
    return db.execute("INSERT INTO users (org_id, name, role) VALUES (?, ?, ?)", (org_id, name, role)).lastrowid


def members(db, org_id):
    rows = db.execute("SELECT name FROM users WHERE org_id = ? ORDER BY name", (org_id,))
    return [r["name"] for r in rows]


def messages(db, channel_id, topic):
    rows = db.execute("SELECT sender, body FROM messages WHERE channel_id = ? AND topic = ? ORDER BY id",
                      (channel_id, topic))
    return [dict(r) for r in rows]


def create_organization(db, name, owner_name):
    """Set up a new organization and its owner. Returns the organization id."""
    org_id = db.execute("INSERT INTO organizations (name) VALUES (?)", (name,)).lastrowid
    db.execute("INSERT INTO users (org_id, name, role) VALUES (?, ?, 'owner')", (org_id, owner_name))
    for channel in ("general", "design", "engineering", "social", "random"):
        send(db, create_channel(db, org_id, channel), "welcome", "Welcome Bot", "Welcome to #%s!" % channel)
    return org_id


def create_channel(db, org_id, name):
    return db.execute("INSERT INTO channels (org_id, name) VALUES (?, ?)", (org_id, name)).lastrowid


def send(db, channel_id, topic, sender, body):
    return db.execute("INSERT INTO messages (channel_id, topic, sender, body) VALUES (?, ?, ?, ?)",
                      (channel_id, topic, sender, body)).lastrowid


def list_channels(db, org_id):
    rows = db.execute("SELECT id, name FROM channels WHERE org_id = ? ORDER BY id", (org_id,))
    return [dict(r) for r in rows]


def topics(db, channel_id):
    rows = db.execute("SELECT topic FROM messages WHERE channel_id = ? GROUP BY topic ORDER BY MAX(id) DESC",
                      (channel_id,))
    return [r["topic"] for r in rows]
