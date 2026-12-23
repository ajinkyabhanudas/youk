"""Forum: topics, posts and reader translations."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, locale TEXT);
CREATE TABLE IF NOT EXISTS topics (id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, topic_id INTEGER, user_id INTEGER,
    body TEXT, language TEXT);
CREATE TABLE IF NOT EXISTS translations (post_id INTEGER, language TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, locale="en"):
    return db.execute("INSERT INTO users (name, locale) VALUES (?, ?)", (name, locale)).lastrowid


def add_topic(db, title):
    return db.execute("INSERT INTO topics (title) VALUES (?)", (title,)).lastrowid


def add_post(db, topic_id, user_id, body, language=None):
    return db.execute("INSERT INTO posts (topic_id, user_id, body, language) VALUES (?, ?, ?, ?)",
                      (topic_id, user_id, body, language)).lastrowid


def set_language(db, post_id, language):
    """Used by the language detection job and by moderators."""
    db.execute("UPDATE posts SET language = ? WHERE id = ?", (language, post_id))


def add_translation(db, post_id, language, body):
    db.execute("INSERT INTO translations VALUES (?, ?, ?)", (post_id, language, body))


def read_topic(db, topic_id, reader_id):
    """Posts of a topic, translated into the reader's language where possible."""
    locale = db.execute("SELECT locale FROM users WHERE id = ?", (reader_id,)).fetchone()["locale"]
    result = []
    for post in db.execute("SELECT * FROM posts WHERE topic_id = ? ORDER BY id", (topic_id,)).fetchall():
        body = post["body"]
        if post["language"] and post["language"] != locale:
            row = db.execute("SELECT body FROM translations WHERE post_id = ? AND language = ?",
                             (post["id"], locale)).fetchone()
            body = row["body"] if row else body
        result.append(body)
    return result


def editor_language(db, user_id, reply_to_id=None):
    if reply_to_id:
        parent = db.execute("SELECT language FROM posts WHERE id = ?", (reply_to_id,)).fetchone()
        if parent and parent["language"]:
            return parent["language"]
    row = db.execute("SELECT language FROM posts WHERE user_id = ? AND language IS NOT NULL"
                     " ORDER BY id DESC LIMIT 1", (user_id,)).fetchone()
    return row["language"] if row else None
