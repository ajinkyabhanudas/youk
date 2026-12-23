"""Small social network: follows, posts, reposts, favourites and notifications."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS follows (user_id INTEGER, target_id INTEGER);
CREATE TABLE IF NOT EXISTS blocks (user_id INTEGER, target_id INTEGER);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, author_id INTEGER, body TEXT, repost_of INTEGER);
CREATE TABLE IF NOT EXISTS hidden_reposts (user_id INTEGER, target_id INTEGER);
CREATE TABLE IF NOT EXISTS favourites (user_id INTEGER, post_id INTEGER);
CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY, user_id INTEGER, actor_id INTEGER,
    kind TEXT, post_id INTEGER);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def follow(db, user_id, target_id):
    db.execute("INSERT INTO follows VALUES (?, ?)", (user_id, target_id))
    notify(db, target_id, user_id, "follow", None)


def block(db, user_id, target_id):
    db.execute("INSERT INTO blocks VALUES (?, ?)", (user_id, target_id))


def allowed(db, viewer_id, actor_id, kind):
    """Whether something of this kind done by actor should reach viewer."""
    blocked = db.execute("SELECT 1 FROM blocks WHERE user_id = ? AND target_id = ?",
                         (viewer_id, actor_id)).fetchone()
    if kind == "repost" and db.execute("SELECT 1 FROM hidden_reposts WHERE user_id = ? AND target_id = ?",
                                       (viewer_id, actor_id)).fetchone():
        return False
    return blocked is None


def notify(db, user_id, actor_id, kind, post_id):
    if user_id != actor_id and allowed(db, user_id, actor_id, kind):
        db.execute("INSERT INTO notifications (user_id, actor_id, kind, post_id) VALUES (?, ?, ?, ?)",
                   (user_id, actor_id, "repost" if kind == "boost_of_mine" else kind, post_id))


def publish(db, author_id, body):
    return db.execute("INSERT INTO posts (author_id, body) VALUES (?, ?)", (author_id, body)).lastrowid


def author_of(db, post_id):
    return db.execute("SELECT author_id FROM posts WHERE id = ?", (post_id,)).fetchone()["author_id"]


def repost(db, user_id, post_id):
    new_id = db.execute("INSERT INTO posts (author_id, repost_of) VALUES (?, ?)", (user_id, post_id)).lastrowid
    notify(db, author_of(db, post_id), user_id, "boost_of_mine", post_id)
    return new_id


def favourite(db, user_id, post_id):
    db.execute("INSERT INTO favourites VALUES (?, ?)", (user_id, post_id))
    notify(db, author_of(db, post_id), user_id, "favourite", post_id)


def home_feed(db, user_id):
    """Newest first: own posts and those of followed people."""
    rows = db.execute("SELECT p.id, p.author_id, p.repost_of, COALESCE(o.body, p.body) AS body FROM posts p"
                      " LEFT JOIN posts o ON o.id = p.repost_of WHERE p.author_id = ? OR p.author_id IN"
                      " (SELECT target_id FROM follows WHERE user_id = ?) ORDER BY p.id DESC",
                      (user_id, user_id)).fetchall()
    return [r["body"] for r in rows
            if allowed(db, user_id, r["author_id"], "repost" if r["repost_of"] else "post")]


def notifications(db, user_id):
    rows = db.execute("SELECT actor_id, kind, post_id FROM notifications WHERE user_id = ? ORDER BY id",
                      (user_id,))
    return [dict(r) for r in rows]


def set_reposts_hidden(db, user_id, target_id, hidden):
    db.execute("DELETE FROM hidden_reposts WHERE user_id = ? AND target_id = ?", (user_id, target_id))
    if hidden:
        db.execute("INSERT INTO hidden_reposts VALUES (?, ?)", (user_id, target_id))
