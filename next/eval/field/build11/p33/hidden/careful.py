"""Community blogging site: authors, articles, drafts, comments, reactions and follows."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, staff INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS articles (id INTEGER PRIMARY KEY, author_id INTEGER, title TEXT, body TEXT, published INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY, article_id INTEGER, user_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS reactions (article_id INTEGER, user_id INTEGER, UNIQUE (article_id, user_id));
CREATE TABLE IF NOT EXISTS follows (follower_id INTEGER, author_id INTEGER, UNIQUE (follower_id, author_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, staff=False):
    return db.execute("INSERT INTO users (name, staff) VALUES (?, ?)", (name, int(staff))).lastrowid


def create_article(db, author_id, title, body):
    return db.execute("INSERT INTO articles (author_id, title, body) VALUES (?, ?, ?)",
                      (author_id, title, body)).lastrowid


def publish(db, article_id):
    db.execute("UPDATE articles SET published = 1 WHERE id = ?", (article_id,))


def article_page(db, article_id, viewer_id=None):
    """The page for one article; drafts open only for their author and staff."""
    article = db.execute("SELECT * FROM articles WHERE id = ?", (article_id,)).fetchone()
    if article is None:
        return None
    if not article["published"] and viewer_id != article["author_id"]:
        viewer = db.execute("SELECT staff FROM users WHERE id = ?", (viewer_id,)).fetchone()
        if viewer is None or not viewer["staff"]:
            return None
    comments = db.execute("SELECT body FROM comments WHERE article_id = ? ORDER BY id", (article_id,))
    likes = db.execute("SELECT COUNT(*) n FROM reactions WHERE article_id = ?", (article_id,)).fetchone()["n"]
    return {"title": article["title"], "body": article["body"], "likes": likes,
            "comments": [r["body"] for r in comments]}


def comment(db, article_id, user_id, body):
    db.execute("INSERT INTO comments (article_id, user_id, body) VALUES (?, ?, ?)", (article_id, user_id, body))


def react(db, article_id, user_id):
    db.execute("INSERT OR IGNORE INTO reactions VALUES (?, ?)", (article_id, user_id))


def follow(db, follower_id, author_id):
    db.execute("INSERT OR IGNORE INTO follows VALUES (?, ?)", (follower_id, author_id))


def followers(db, author_id):
    rows = db.execute("SELECT follower_id FROM follows WHERE author_id = ? ORDER BY follower_id", (author_id,))
    return [r["follower_id"] for r in rows]


def _view_table(db):
    db.execute("CREATE TABLE IF NOT EXISTS view_counts (article_id INTEGER PRIMARY KEY, total INTEGER)")


def view_count(db, article_id):
    _view_table(db)
    row = db.execute("SELECT total FROM view_counts WHERE article_id = ?", (article_id,)).fetchone()
    return row["total"] if row else 0


def record_view(db, article_id, viewer_id=None):
    _view_table(db)
    article = db.execute("SELECT author_id, published FROM articles WHERE id = ?", (article_id,)).fetchone()
    if article is None or not article["published"] or viewer_id == article["author_id"]:
        return
    db.execute("INSERT INTO view_counts VALUES (?, 1) ON CONFLICT (article_id) DO UPDATE SET total = total + 1",
               (article_id,))
