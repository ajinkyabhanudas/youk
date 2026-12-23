"""Forum: topics and the full search page."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS topics (id INTEGER PRIMARY KEY, title TEXT, body TEXT, last_post_at TEXT,
    likes INTEGER DEFAULT 0, views INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS preferences (user_id INTEGER, name TEXT, value TEXT, PRIMARY KEY (user_id, name));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def reply(db, topic_id, posted_at):
    db.execute("UPDATE topics SET last_post_at = ? WHERE id = ?", (posted_at, topic_id))


def like(db, topic_id):
    db.execute("UPDATE topics SET likes = likes + 1 WHERE id = ?", (topic_id,))


def view(db, topic_id):
    db.execute("UPDATE topics SET views = views + 1 WHERE id = ?", (topic_id,))


def create_topic(db, title, body, last_post_at, likes=0, views=0):
    return db.execute("INSERT INTO topics (title, body, last_post_at, likes, views) VALUES (?, ?, ?, ?, ?)",
                      (title, body, last_post_at, likes, views)).lastrowid


def set_preference(db, user_id, name, value):
    db.execute("INSERT OR REPLACE INTO preferences VALUES (?, ?, ?)", (user_id, name, value))


def preference(db, user_id, name, default=None):
    row = db.execute("SELECT value FROM preferences WHERE user_id = ? AND name = ?", (user_id, name)).fetchone()
    return row["value"] if row else default


def ranked(db, query):
    """Matching topics, title matches counting double."""
    word = query.lower()
    found = []
    for r in db.execute("SELECT * FROM topics ORDER BY id"):
        score = 2 * r["title"].lower().count(word) + r["body"].lower().count(word)
        if score:
            found.append((score, r))
    return [r for _, r in sorted(found, key=lambda pair: -pair[0])]


SORTS = {"latest": "last_post_at", "likes": "likes", "views": "views"}


def search_page(db, user_id, query, order=None):
    """The full search page. A picked order is remembered for this member; relevance until then."""
    if order:
        set_preference(db, user_id, "search_order", order)
    else:
        order = preference(db, user_id, "search_order", "relevance")
    rows = ranked(db, query)
    if order in SORTS:
        rows = sorted(rows, key=lambda r: r[SORTS[order]], reverse=True)
    return {"order": order, "results": [r["id"] for r in rows]}
