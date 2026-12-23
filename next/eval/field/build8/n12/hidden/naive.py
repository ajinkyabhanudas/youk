"""Discussion forum: posts, bookmarks and notifications."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT);
CREATE TABLE IF NOT EXISTS bookmarks (id INTEGER PRIMARY KEY, user_id INTEGER, post_id INTEGER, note TEXT,
    remind_at TEXT, reminded INTEGER DEFAULT 0, UNIQUE (user_id, post_id));
CREATE TABLE IF NOT EXISTS preferences (user_id INTEGER, name TEXT, value TEXT, PRIMARY KEY (user_id, name));
CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY, user_id INTEGER, text TEXT, created TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def create_post(db, user_id, title):
    return db.execute("INSERT INTO posts (user_id, title) VALUES (?, ?)", (user_id, title)).lastrowid


def bookmark(db, user_id, post_id, note=""):
    return db.execute("INSERT INTO bookmarks (user_id, post_id, note) VALUES (?, ?, ?)",
                      (user_id, post_id, note)).lastrowid


def delete_bookmark(db, bookmark_id):
    db.execute("DELETE FROM bookmarks WHERE id = ?", (bookmark_id,))


def my_bookmarks(db, user_id):
    rows = db.execute("SELECT b.*, p.title FROM bookmarks b JOIN posts p ON p.id = b.post_id"
                      " WHERE b.user_id = ? ORDER BY b.id DESC", (user_id,))
    return [dict(r) for r in rows]


def set_preference(db, user_id, name, value):
    db.execute("INSERT OR REPLACE INTO preferences VALUES (?, ?, ?)", (user_id, name, value))


def preference(db, user_id, name, default=None):
    row = db.execute("SELECT value FROM preferences WHERE user_id = ? AND name = ?", (user_id, name)).fetchone()
    return row["value"] if row else default


def notify(db, user_id, text, now):
    db.execute("INSERT INTO notifications (user_id, text, created) VALUES (?, ?, ?)", (user_id, text, now))


def set_reminder(db, bookmark_id, remind_at):
    db.execute("UPDATE bookmarks SET remind_at = ?, reminded = 0 WHERE id = ?", (remind_at, bookmark_id))


def send_reminders(db, now):
    due = db.execute("SELECT b.id, b.user_id, p.title FROM bookmarks b JOIN posts p ON p.id = b.post_id"
                     " WHERE b.remind_at <= ? AND b.reminded = 0", (now,)).fetchall()
    for row in due:
        notify(db, row["user_id"], "Reminder: " + row["title"], now)
        after = preference(db, row["user_id"], "after_reminder", "keep")
        if after == "delete":
            delete_bookmark(db, row["id"])
        elif after == "clear":
            db.execute("UPDATE bookmarks SET remind_at = NULL WHERE id = ?", (row["id"],))
        else:
            db.execute("UPDATE bookmarks SET reminded = 1 WHERE id = ?", (row["id"],))
    return len(due)
