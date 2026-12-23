"""Business records with followers, a discussion thread and chat channels."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS people (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT);
CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS followers (record_id INTEGER, person_id INTEGER, UNIQUE (record_id, person_id));
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, record_id INTEGER, author_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS inbox (id INTEGER PRIMARY KEY, person_id INTEGER, post_id INTEGER, read INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS channel_members (channel_id INTEGER, person_id INTEGER, last_seen INTEGER DEFAULT 0,
    UNIQUE (channel_id, person_id));
CREATE TABLE IF NOT EXISTS channel_followers (record_id INTEGER, channel_id INTEGER, UNIQUE (record_id, channel_id));
CREATE TABLE IF NOT EXISTS channel_messages (id INTEGER PRIMARY KEY, channel_id INTEGER, author_id INTEGER, body TEXT);
"""


def init(db):
    db.executescript(SCHEMA)


def add_person(db, name, email=None):
    return db.execute("INSERT INTO people (name, email) VALUES (?, ?)", (name, email)).lastrowid


def add_record(db, kind, title):
    return db.execute("INSERT INTO records (kind, title) VALUES (?, ?)", (kind, title)).lastrowid


def follow(db, record_id, person_id):
    db.execute("INSERT OR IGNORE INTO followers VALUES (?, ?)", (record_id, person_id))


def unfollow(db, record_id, person_id):
    db.execute("DELETE FROM followers WHERE record_id = ? AND person_id = ?", (record_id, person_id))


def post_on_record(db, record_id, author_id, body):
    """Post in the record's thread and put it in the inbox of everyone else who follows."""
    post_id = db.execute("INSERT INTO posts (record_id, author_id, body) VALUES (?, ?, ?)",
                         (record_id, author_id, body)).lastrowid
    db.execute("INSERT INTO inbox (person_id, post_id) SELECT person_id, ? FROM followers "
               "WHERE record_id = ? AND person_id != ?", (post_id, record_id, author_id))
    channels = db.execute("SELECT channel_id FROM channel_followers WHERE record_id = ?", (record_id,)).fetchall()
    for (channel_id,) in channels:
        post_in_channel(db, channel_id, author_id, body)
    return post_id


def inbox(db, person_id):
    rows = db.execute("SELECT p.body FROM inbox i JOIN posts p ON p.id = i.post_id "
                      "WHERE i.person_id = ? AND i.read = 0 ORDER BY i.id", (person_id,))
    return [r[0] for r in rows]


def add_channel(db, name, member_ids=()):
    channel_id = db.execute("INSERT INTO channels (name) VALUES (?)", (name,)).lastrowid
    for person_id in member_ids:
        db.execute("INSERT INTO channel_members (channel_id, person_id) VALUES (?, ?)", (channel_id, person_id))
    return channel_id


def post_in_channel(db, channel_id, author_id, body):
    return db.execute("INSERT INTO channel_messages (channel_id, author_id, body) VALUES (?, ?, ?)",
                      (channel_id, author_id, body)).lastrowid


def channel_messages(db, channel_id):
    rows = db.execute("SELECT body FROM channel_messages WHERE channel_id = ? ORDER BY id", (channel_id,))
    return [r[0] for r in rows]


def unread_count(db, channel_id, person_id):
    return db.execute("SELECT COUNT(*) FROM channel_messages c JOIN channel_members m ON m.channel_id = c.channel_id "
                      "WHERE c.channel_id = ? AND m.person_id = ? AND c.id > m.last_seen AND c.author_id != ?",
                      (channel_id, person_id, person_id)).fetchone()[0]


def mark_channel_read(db, channel_id, person_id):
    db.execute("UPDATE channel_members SET last_seen = (SELECT COALESCE(MAX(id), 0) FROM channel_messages "
               "WHERE channel_id = ?) WHERE channel_id = ? AND person_id = ?", (channel_id, channel_id, person_id))


def follow_with_channel(db, record_id, channel_id):
    db.execute("INSERT OR IGNORE INTO channel_followers VALUES (?, ?)", (record_id, channel_id))
