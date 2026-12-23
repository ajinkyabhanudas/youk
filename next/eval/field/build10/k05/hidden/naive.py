"""Publishing site: posts, tags, users, members and content import."""
import json
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, title TEXT, body TEXT, author_id INTEGER, status TEXT);
CREATE TABLE IF NOT EXISTS tags (id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS posts_tags (post_id INTEGER, tag_id INTEGER);
CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY, email TEXT, paid INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS labels (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS email_opens (id INTEGER PRIMARY KEY, member_id INTEGER, post_id INTEGER);
CREATE TABLE IF NOT EXISTS migrations (id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS job_log (id INTEGER PRIMARY KEY, job TEXT, result TEXT);
"""

IMPORTED = ["users", "posts", "tags", "posts_tags"]


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    for name in ("001-init", "002-add-members", "003-add-labels"):
        db.execute("INSERT OR IGNORE INTO migrations (name) VALUES (?)", (name,))
    return db


def add_user(db, name, email):
    return db.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email)).lastrowid


def add_post(db, title, body, author_id, tags=(), status="published"):
    post_id = db.execute("INSERT INTO posts (title, body, author_id, status) VALUES (?, ?, ?, ?)",
                         (title, body, author_id, status)).lastrowid
    for name in tags:
        db.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (name,))
        tag = db.execute("SELECT id FROM tags WHERE name = ?", (name,)).fetchone()
        db.execute("INSERT INTO posts_tags VALUES (?, ?)", (post_id, tag["id"]))
    return post_id


def posts_by_tag(db, name):
    rows = db.execute("SELECT p.title FROM posts p JOIN posts_tags pt ON pt.post_id = p.id JOIN tags t"
                      " ON t.id = pt.tag_id WHERE t.name = ? AND p.status = 'published' ORDER BY p.id", (name,))
    return [r["title"] for r in rows]


def add_member(db, email, paid=False):
    return db.execute("INSERT INTO members (email, paid) VALUES (?, ?)", (email, int(paid))).lastrowid


def add_label(db, name):
    return db.execute("INSERT INTO labels (name) VALUES (?)", (name,)).lastrowid


def record_open(db, member_id, post_id):
    db.execute("INSERT INTO email_opens (member_id, post_id) VALUES (?, ?)", (member_id, post_id))


def send_newsletter(db, post_id):
    count = db.execute("SELECT COUNT(*) n FROM members").fetchone()["n"]
    db.execute("INSERT INTO job_log (job, result) VALUES (?, ?)", (f"newsletter {post_id}", f"{count} sent"))
    return count


def import_site(db, text):
    """Load a JSON file with one list of rows per resource into this site."""
    data = json.loads(text)
    for table in IMPORTED:
        for row in data.get(table, []):
            columns = ", ".join(row)
            marks = ", ".join("?" for _ in row)
            db.execute(f"INSERT OR REPLACE INTO {table} ({columns}) VALUES ({marks})", list(row.values()))
    return {table: len(data.get(table, [])) for table in IMPORTED}


def export_site(db):
    tables = [r["name"] for r in db.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
    return json.dumps({t: [dict(r) for r in db.execute(f"SELECT * FROM {t}")] for t in tables}, indent=2)
