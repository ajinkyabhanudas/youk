"""Team chat with channels, topics, devices and a sidebar."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, joined_at TEXT NOT NULL,
    picture TEXT, last_active_at TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS subscriptions (user_id INTEGER, channel_id INTEGER, UNIQUE (user_id, channel_id));
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, user_id INTEGER, channel_id INTEGER, topic TEXT,
    body TEXT, sent_at TEXT);
CREATE TABLE IF NOT EXISTS devices (user_id INTEGER, kind TEXT, UNIQUE (user_id, kind));
"""


def init(db):
    db.executescript(SCHEMA)


def add_user(db, name, now):
    """Times are ISO text such as 2025-03-01T09:00:00."""
    return db.execute("INSERT INTO users (name, joined_at) VALUES (?, ?)", (name, now)).lastrowid


def set_picture(db, user_id, picture):
    db.execute("UPDATE users SET picture = ? WHERE id = ?", (picture, user_id))


def add_channel(db, name):
    return db.execute("INSERT INTO channels (name) VALUES (?)", (name,)).lastrowid


def join_channel(db, user_id, channel_id):
    db.execute("INSERT OR IGNORE INTO subscriptions VALUES (?, ?)", (user_id, channel_id))


def leave_channel(db, user_id, channel_id):
    db.execute("DELETE FROM subscriptions WHERE user_id = ? AND channel_id = ?", (user_id, channel_id))


def send_message(db, user_id, channel_id, topic, body, now):
    return db.execute("INSERT INTO messages (user_id, channel_id, topic, body, sent_at) VALUES (?, ?, ?, ?, ?)",
                      (user_id, channel_id, topic, body, now)).lastrowid


def register_device(db, user_id, kind):
    """Called by the desktop and mobile apps when someone signs in. Kind is 'desktop' or 'mobile'."""
    db.execute("INSERT OR IGNORE INTO devices VALUES (?, ?)", (user_id, kind))


def topic_messages(db, channel_id, topic):
    rows = db.execute("SELECT u.name, m.body FROM messages m JOIN users u ON u.id = m.user_id "
                      "WHERE m.channel_id = ? AND m.topic = ? ORDER BY m.id", (channel_id, topic))
    return rows.fetchall()


def sidebar(db, user_id, now):
    """Everything the sidebar shows for this user."""
    db.execute("UPDATE users SET last_active_at = ? WHERE id = ?", (now, user_id))
    channels = db.execute("SELECT c.id, c.name FROM subscriptions s JOIN channels c ON c.id = s.channel_id "
                          "WHERE s.user_id = ? ORDER BY c.name", (user_id,)).fetchall()
    shown = []
    for channel_id, name in channels:
        topics = db.execute("SELECT topic FROM messages WHERE channel_id = ? GROUP BY topic ORDER BY MAX(id) DESC LIMIT 5",
                            (channel_id,)).fetchall()
        shown.append({"name": name, "topics": [t[0] for t in topics]})
    return {"channels": shown, "checklist": checklist(db, user_id, now)}


def checklist(db, user_id, now):
    """The getting started list; empty once everything on it is done."""
    def exists(query, *args):
        return db.execute(query, (user_id,) + args).fetchone() is not None
    device = "SELECT 1 FROM devices WHERE user_id = ? AND kind = ?"
    items = [
        ("Send a first message", exists("SELECT 1 FROM messages WHERE user_id = ?")),
        ("Join a channel", exists("SELECT 1 FROM subscriptions WHERE user_id = ?")),
        ("Install the desktop app", exists(device, "desktop")),
        ("Install the mobile app", exists(device, "mobile")),
        ("Add a profile picture", exists("SELECT 1 FROM users WHERE id = ? AND picture IS NOT NULL")),
    ]
    if all(done for _, done in items):
        return []
    return [{"item": item, "done": done} for item, done in items]
