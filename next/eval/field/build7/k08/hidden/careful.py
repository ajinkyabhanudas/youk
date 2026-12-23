"""Publishing platform: staff accounts, posts, newsletter members and the product changelog."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS staff (id INTEGER PRIMARY KEY, name TEXT NOT NULL, role TEXT NOT NULL,
    created_at TEXT NOT NULL, last_visit_at TEXT);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, author_id INTEGER, title TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft', published_at TEXT);
CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY, email TEXT UNIQUE, paid INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS changelog_seen (staff_id INTEGER, entry_id INTEGER, UNIQUE (staff_id, entry_id));
CREATE TABLE IF NOT EXISTS changelog (id INTEGER PRIMARY KEY, title TEXT NOT NULL, url TEXT,
    published_at TEXT NOT NULL);
"""


def init(db):
    db.executescript(SCHEMA)


def add_staff(db, name, role, now):
    """Times are ISO text such as 2025-03-01T09:00:00."""
    return db.execute("INSERT INTO staff (name, role, created_at) VALUES (?, ?, ?)", (name, role, now)).lastrowid


def visit_admin(db, staff_id, now):
    """Called whenever a staff member opens the admin area. Returns what the home screen shows."""
    db.execute("UPDATE staff SET last_visit_at = ? WHERE id = ?", (now, staff_id))
    drafts = db.execute("SELECT COUNT(*) FROM posts WHERE author_id = ? AND status = 'draft'", (staff_id,)).fetchone()[0]
    members, paid = db.execute("SELECT COUNT(*), COALESCE(SUM(paid), 0) FROM members").fetchone()
    return {"drafts": drafts, "members": members, "paid_members": paid}


def list_staff(db):
    rows = db.execute("SELECT id, name, role, last_visit_at FROM staff ORDER BY name")
    return [dict(zip(("id", "name", "role", "last_visit_at"), r)) for r in rows]


def write_post(db, author_id, title):
    return db.execute("INSERT INTO posts (author_id, title) VALUES (?, ?)", (author_id, title)).lastrowid


def publish_post(db, post_id, now):
    db.execute("UPDATE posts SET status = 'published', published_at = ? WHERE id = ?", (now, post_id))


def add_member(db, email, paid=False):
    return db.execute("INSERT INTO members (email, paid) VALUES (?, ?)", (email, int(paid))).lastrowid


def add_changelog_entry(db, title, now, url=None):
    return db.execute("INSERT INTO changelog (title, url, published_at) VALUES (?, ?, ?)",
                      (title, url, now)).lastrowid


def changelog(db):
    """The public changelog page, newest first."""
    rows = db.execute("SELECT id, title, url, published_at FROM changelog ORDER BY published_at DESC, id DESC")
    return [dict(zip(("id", "title", "url", "published_at"), r)) for r in rows]


def whats_new(db, staff_id, now):
    """Changelog entries this staff member has not seen yet, newest first."""
    joined = db.execute("SELECT created_at FROM staff WHERE id = ?", (staff_id,)).fetchone()[0]
    seen = {r[0] for r in db.execute("SELECT entry_id FROM changelog_seen WHERE staff_id = ?", (staff_id,))}
    return [e for e in changelog(db) if e["id"] not in seen and e["published_at"] <= now and e["published_at"] > joined]


def mark_whats_new_seen(db, staff_id, now):
    db.executemany("INSERT OR IGNORE INTO changelog_seen VALUES (?, ?)",
                   [(staff_id, e["id"]) for e in whats_new(db, staff_id, now)])
