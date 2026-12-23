"""Forum: posts, their edit history, site settings and member preferences."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, staff INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, user_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS revisions (id INTEGER PRIMARY KEY, post_id INTEGER, old_body TEXT);
CREATE TABLE IF NOT EXISTS site_settings (name TEXT PRIMARY KEY, value INTEGER);
CREATE TABLE IF NOT EXISTS preferences (user_id INTEGER, name TEXT, value INTEGER, PRIMARY KEY (user_id, name));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


MEMBER_PREFERENCES = ["email_digests", "hide_presence", "public_edit_history"]


def add_user(db, name, staff=False):
    return db.execute("INSERT INTO users (name, staff) VALUES (?, ?)", (name, int(staff))).lastrowid


def set_site_setting(db, name, value):
    db.execute("INSERT OR REPLACE INTO site_settings VALUES (?, ?)", (name, int(value)))


def site_setting(db, name):
    row = db.execute("SELECT value FROM site_settings WHERE name = ?", (name,)).fetchone()
    return bool(row and row["value"])


def preferences_page(db, user_id):
    """Names of the options on a member's preferences page."""
    return list(MEMBER_PREFERENCES)


def set_preference(db, user_id, name, value):
    if name not in preferences_page(db, user_id):
        raise ValueError("Unknown preference")
    db.execute("INSERT OR REPLACE INTO preferences VALUES (?, ?, ?)", (user_id, name, int(value)))


def create_post(db, user_id, body):
    return db.execute("INSERT INTO posts (user_id, body) VALUES (?, ?)", (user_id, body)).lastrowid


def edit_post(db, post_id, body):
    db.execute("INSERT INTO revisions (post_id, old_body) SELECT id, body FROM posts WHERE id = ?", (post_id,))
    db.execute("UPDATE posts SET body = ? WHERE id = ?", (body, post_id))


def post_history(db, viewer_id, post_id):
    """Earlier versions of a post, oldest first, or None if the viewer may not see them."""
    author = db.execute("SELECT user_id FROM posts WHERE id = ?", (post_id,)).fetchone()["user_id"]
    staff = db.execute("SELECT staff FROM users WHERE id = ?", (viewer_id,)).fetchone()["staff"]
    opted = db.execute("SELECT value FROM preferences WHERE user_id = ? AND name = 'public_edit_history'",
                       (author,)).fetchone()
    if not (staff or viewer_id == author or site_setting(db, "history_public") or (opted and opted["value"])):
        return None
    rows = db.execute("SELECT old_body FROM revisions WHERE post_id = ? ORDER BY id", (post_id,))
    return [r["old_body"] for r in rows]
