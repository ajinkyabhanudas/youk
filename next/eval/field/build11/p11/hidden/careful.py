"""Forum: topics, posts, flags, private messages and a weekly digest."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, staff INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS topics (id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, topic_id INTEGER, user_id INTEGER, raw TEXT,
    created TEXT, removed_at TEXT);
CREATE TABLE IF NOT EXISTS flags (id INTEGER PRIMARY KEY, post_id INTEGER, user_id INTEGER, reason TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, to_user_id INTEGER, title TEXT, body TEXT, created TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, staff=False):
    return db.execute("INSERT INTO users (name, staff) VALUES (?, ?)", (name, int(staff))).lastrowid


def create_topic(db, title):
    return db.execute("INSERT INTO topics (title) VALUES (?)", (title,)).lastrowid


def create_post(db, topic_id, user_id, raw, now):
    return db.execute("INSERT INTO posts (topic_id, user_id, raw, created) VALUES (?, ?, ?, ?)",
                      (topic_id, user_id, raw, now)).lastrowid


def topic_posts(db, topic_id):
    rows = db.execute("SELECT * FROM posts WHERE topic_id = ? AND removed_at IS NULL ORDER BY id", (topic_id,))
    return [dict(r) for r in rows]


def flag_post(db, post_id, user_id, reason):
    return db.execute("INSERT INTO flags (post_id, user_id, reason) VALUES (?, ?, ?)",
                      (post_id, user_id, reason)).lastrowid


def send_message(db, to_user_id, title, body, now):
    return db.execute("INSERT INTO messages (to_user_id, title, body, created) VALUES (?, ?, ?, ?)",
                      (to_user_id, title, body, now)).lastrowid


def collapsed(summary, text):
    """Markup for a section the reader can open."""
    return f"[details=\"{summary}\"]\n{text}\n[/details]"


def send_digest(db, user_id, since, now):
    rows = db.execute("SELECT t.title, p.raw FROM posts p JOIN topics t ON t.id = p.topic_id"
                      " WHERE p.created >= ? AND p.removed_at IS NULL ORDER BY p.id", (since,)).fetchall()
    body = "\n\n".join(collapsed(r["title"], r["raw"]) for r in rows)
    return send_message(db, user_id, "This week on the forum", body, now)


def remove_flagged_post(db, post_id, moderator_id, now):
    post = db.execute("SELECT p.*, t.title FROM posts p JOIN topics t ON t.id = p.topic_id WHERE p.id = ?",
                      (post_id,)).fetchone()
    flag = db.execute("SELECT reason FROM flags WHERE post_id = ? ORDER BY id DESC", (post_id,)).fetchone()
    db.execute("UPDATE posts SET removed_at = ? WHERE id = ?", (now, post_id))
    body = (f"Your post in \"{post['title']}\" was removed. Reason: {flag['reason']}\n\n"
            + "It began: \"" + post["raw"][:60] + "...\"\n\n"
            + collapsed("Your removed post", post["raw"]))
    return send_message(db, post["user_id"], "Your post was removed", body, now)
