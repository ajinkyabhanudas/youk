"""Team chat: accounts, topics and the banners shown across the top of the app."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, joined_on TEXT, email_verified INTEGER,
                                  desktop_notifications INTEGER DEFAULT 0, avatar TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, sender_id INTEGER, stream TEXT, topic TEXT,
                                     content TEXT, sent_on TEXT);
CREATE TABLE IF NOT EXISTS topic_policy (user_id INTEGER, stream TEXT, topic TEXT, policy TEXT,
                                         UNIQUE (user_id, stream, topic));
CREATE TABLE IF NOT EXISTS dismissed (user_id INTEGER, banner TEXT, UNIQUE (user_id, banner));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, joined_on, email_verified=False):
    return db.execute("INSERT INTO users (name, joined_on, email_verified) VALUES (?, ?, ?)",
                      (name, joined_on, int(email_verified))).lastrowid


def send_message(db, sender_id, stream, topic, content, sent_on):
    return db.execute("INSERT INTO messages (sender_id, stream, topic, content, sent_on) VALUES (?, ?, ?, ?, ?)",
                      (sender_id, stream, topic, content, sent_on)).lastrowid


def set_topic_policy(db, user_id, stream, topic, policy):
    if policy not in ("follow", "unmute", "mute", "default"):
        raise ValueError(policy)
    db.execute("INSERT OR REPLACE INTO topic_policy VALUES (?, ?, ?, ?)", (user_id, stream, topic, policy))


def topic_policy(db, user_id, stream, topic):
    row = db.execute("SELECT policy FROM topic_policy WHERE user_id = ? AND stream = ? AND topic = ?",
                     (user_id, stream, topic)).fetchone()
    return row["policy"] if row else "default"


def dismiss_banner(db, user_id, banner):
    db.execute("INSERT OR IGNORE INTO dismissed VALUES (?, ?)", (user_id, banner))


def is_dismissed(db, user_id, banner):
    return db.execute("SELECT 1 FROM dismissed WHERE user_id = ? AND banner = ?",
                      (user_id, banner)).fetchone() is not None


def account_banners(db, user_id):
    """Banners currently shown to this person about their account."""
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    shown = []
    if not user["email_verified"]:
        shown.append("Please confirm your email address.")
    if not user["desktop_notifications"] and not is_dismissed(db, user_id, "notifications"):
        shown.append("Turn on desktop notifications so you don't miss messages.")
    if not user["avatar"] and not is_dismissed(db, user_id, "avatar"):
        shown.append("Add a profile picture so teammates recognise you.")
    return shown

FOLLOW_LAUNCH = "2024-05-01"


def follow_banner(db, user_id, today):
    user = db.execute("SELECT joined_on FROM users WHERE id = ?", (user_id,)).fetchone()
    if user["joined_on"] >= FOLLOW_LAUNCH or is_dismissed(db, user_id, "follow_topics"):
        return None
    return "New: follow or unmute a topic from its menu to choose which conversations reach you."


def dismiss_follow_banner(db, user_id):
    dismiss_banner(db, user_id, "follow_topics")
