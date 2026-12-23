"""Team chat: conversations, discussion threads on records, and an assistant bot."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, is_bot INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS conversations (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS members (conversation_id INTEGER, user_id INTEGER, UNIQUE (conversation_id, user_id));
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, conversation_id INTEGER, author_id INTEGER, body TEXT,
    only_for INTEGER);
CREATE TABLE IF NOT EXISTS mentions (message_id INTEGER, user_id INTEGER);
"""
BOT_NAME = "helper"
HELP_TEXT = "Type @name to mention someone, /help to see this again."


def init(db):
    db.executescript(SCHEMA)
    db.execute("INSERT OR IGNORE INTO users (name, is_bot) VALUES (?, 1)", (BOT_NAME,))


def bot_id(db):
    return db.execute("SELECT id FROM users WHERE is_bot = 1").fetchone()[0]


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def open_conversation(db, title, member_ids, kind="chat"):
    """Kind is 'chat' for a conversation or 'record' for the discussion thread of a record."""
    conversation_id = db.execute("INSERT INTO conversations (kind, title) VALUES (?, ?)", (kind, title)).lastrowid
    db.executemany("INSERT OR IGNORE INTO members VALUES (?, ?)", [(conversation_id, m) for m in member_ids])
    return conversation_id


def add_message(db, conversation_id, author_id, body, only_for=None):
    return db.execute("INSERT INTO messages (conversation_id, author_id, body, only_for) VALUES (?, ?, ?, ?)",
                      (conversation_id, author_id, body, only_for)).lastrowid


def post_message(db, conversation_id, author_id, body):
    """Post what a user typed. Returns the id of the message."""
    if body.strip() == "/help":
        return add_message(db, conversation_id, bot_id(db), HELP_TEXT, only_for=author_id)
    message_id = add_message(db, conversation_id, author_id, body)
    words = {w.strip(".,!?:;").lower() for w in body.split()}
    for user_id, name in db.execute("SELECT id, name FROM users").fetchall():
        if "@" + name.lower() in words:
            db.execute("INSERT INTO mentions VALUES (?, ?)", (message_id, user_id))
            if user_id == bot_id(db) and author_id != user_id:
                add_message(db, conversation_id, user_id, "Pong", only_for=author_id)
    return message_id


def read_conversation(db, conversation_id, user_id):
    """The messages this user sees, oldest first."""
    rows = db.execute("SELECT u.name, m.body FROM messages m JOIN users u ON u.id = m.author_id "
                      "WHERE m.conversation_id = ? AND (m.only_for IS NULL OR m.only_for = ?) ORDER BY m.id",
                      (conversation_id, user_id))
    return [{"author": r[0], "body": r[1]} for r in rows]


def my_mentions(db, user_id):
    rows = db.execute("SELECT m.body FROM mentions n JOIN messages m ON m.id = n.message_id "
                      "WHERE n.user_id = ? ORDER BY m.id", (user_id,))
    return [r[0] for r in rows]


def my_conversations(db, user_id):
    rows = db.execute("SELECT c.title FROM conversations c JOIN members m ON m.conversation_id = c.id "
                      "WHERE m.user_id = ? ORDER BY c.title", (user_id,))
    return [r[0] for r in rows]
