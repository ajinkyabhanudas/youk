"""Team chat: channels and the form for adding people to a new one."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS members (channel_id INTEGER, user_id INTEGER, PRIMARY KEY (channel_id, user_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def rename_channel(db, channel_id, name):
    db.execute("UPDATE channels SET name = ? WHERE id = ?", (name, channel_id))


def leave_channel(db, channel_id, user_id):
    db.execute("DELETE FROM members WHERE channel_id = ? AND user_id = ?", (channel_id, user_id))


def channels_of(db, user_id):
    rows = db.execute("SELECT c.name FROM channels c JOIN members m ON m.channel_id = c.id"
                      " WHERE m.user_id = ? ORDER BY c.name", (user_id,))
    return [r["name"] for r in rows]


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def create_channel(db, name, user_ids=(), copy_from=()):
    """Create a channel with the ticked users plus the members of the channels to copy from."""
    channel_id = db.execute("INSERT INTO channels (name) VALUES (?)", (name,)).lastrowid
    people = set(user_ids)
    for other in copy_from:
        people.update(member_ids(db, other))
    db.executemany("INSERT INTO members VALUES (?, ?)", [(channel_id, u) for u in sorted(people)])
    return channel_id


def member_ids(db, channel_id):
    rows = db.execute("SELECT user_id FROM members WHERE channel_id = ? ORDER BY user_id", (channel_id,))
    return [r["user_id"] for r in rows]


def new_channel_form(db):
    """What the form lists: users to tick and channels to copy members from."""
    return {"users": [dict(r) for r in db.execute("SELECT id, name FROM users ORDER BY name")],
            "channels": [dict(r) for r in db.execute("SELECT id, name FROM channels ORDER BY name")]}


def filter_form(db, query):
    word = query.lower()
    form = new_channel_form(db)
    return {kind: [row["id"] for row in rows if word in row["name"].lower()] for kind, rows in form.items()}


def check_all(db, query):
    """Ticks every row the filter leaves visible, in both lists."""
    return filter_form(db, query)
