"""Discussion forum: members, topics, site settings and daily jobs."""
import datetime
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY, name TEXT UNIQUE, joined TEXT, last_seen TEXT);
CREATE TABLE IF NOT EXISTS topics (id INTEGER PRIMARY KEY, title TEXT, closed INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, topic_id INTEGER, member_id INTEGER, body TEXT, day TEXT);
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value INTEGER);
"""

DEFAULTS = {"min_post_length": 5, "close_topics_after_days": 365, "delete_inactive_after_days": 0}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def get_setting(db, name):
    row = db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
    return row["value"] if row else DEFAULTS[name]


def set_setting(db, name, value):
    if name not in DEFAULTS:
        raise ValueError("Unknown setting")
    db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, value))


def days_before(today, days):
    """The ISO date that many days before the ISO date today."""
    return (datetime.date.fromisoformat(today) - datetime.timedelta(days=days)).isoformat()


def join(db, name, today):
    return db.execute("INSERT INTO members (name, joined, last_seen) VALUES (?, ?, ?)",
                      (name, today, today)).lastrowid


def visit(db, member_id, today):
    db.execute("UPDATE members SET last_seen = ? WHERE id = ?", (today, member_id))


def member_list(db):
    return [r["name"] for r in db.execute("SELECT name FROM members ORDER BY name")]


def add_topic(db, title):
    return db.execute("INSERT INTO topics (title) VALUES (?)", (title,)).lastrowid


def add_post(db, topic_id, member_id, body, today):
    if db.execute("SELECT closed FROM topics WHERE id = ?", (topic_id,)).fetchone()["closed"]:
        raise ValueError("This topic is closed")
    if len(body) < get_setting(db, "min_post_length"):
        raise ValueError("Post is too short")
    visit(db, member_id, today)
    return db.execute("INSERT INTO posts (topic_id, member_id, body, day) VALUES (?, ?, ?, ?)",
                      (topic_id, member_id, body, today)).lastrowid


def close_old_topics(db, today):
    """Close topics without a new post for the configured number of days."""
    cutoff = days_before(today, get_setting(db, "close_topics_after_days"))
    rows = db.execute("SELECT t.id FROM topics t JOIN posts p ON p.topic_id = t.id WHERE t.closed = 0"
                      " GROUP BY t.id HAVING MAX(p.day) < ?", (cutoff,)).fetchall()
    for row in rows:
        db.execute("UPDATE topics SET closed = 1 WHERE id = ?", (row["id"],))
    return len(rows)


def delete_inactive_members(db, today):
    """Delete members who never posted and were not seen for the configured number of days."""
    days = get_setting(db, "delete_inactive_after_days")
    if not days:
        return []
    cutoff = days_before(today, days)
    rows = db.execute("SELECT id, name FROM members WHERE last_seen < ?"
                      " AND id NOT IN (SELECT member_id FROM posts) ORDER BY name", (cutoff,)).fetchall()
    for row in rows:
        db.execute("DELETE FROM members WHERE id = ?", (row["id"],))
    return [row["name"] for row in rows]


def daily_jobs(db, today):
    """Run once a day; returns what each job did."""
    return {"closed_topics": close_old_topics(db, today),
            "deleted_members": delete_inactive_members(db, today)}
