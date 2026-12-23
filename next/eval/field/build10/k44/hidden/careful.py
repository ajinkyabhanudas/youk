"""Discussion forum: members, topics, replies, private messages and notifications."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, joined_at TEXT);
CREATE TABLE IF NOT EXISTS topics (id INTEGER PRIMARY KEY, author_id INTEGER, title TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS replies (id INTEGER PRIMARY KEY, topic_id INTEGER, author_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS private_messages (id INTEGER PRIMARY KEY, sender_id INTEGER, recipient_id INTEGER,
    body TEXT, sent_at TEXT);
CREATE TABLE IF NOT EXISTS shares (topic_id INTEGER, sender_id INTEGER, member_id INTEGER, shared_at TEXT);
CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY, member_id INTEGER, kind TEXT, topic_id INTEGER,
    text TEXT, created_at TEXT, read INTEGER DEFAULT 0);
"""
MESSAGES_PER_DAY = 20
SHARES_PER_DAY = 20


def init(db):
    db.executescript(SCHEMA)


def add_member(db, name, now):
    """Times are ISO text such as 2025-03-01T09:00:00."""
    return db.execute("INSERT INTO members (name, joined_at) VALUES (?, ?)", (name, now)).lastrowid


def member_name(db, member_id):
    return db.execute("SELECT name FROM members WHERE id = ?", (member_id,)).fetchone()[0]


def add_topic(db, author_id, title):
    return db.execute("INSERT INTO topics (author_id, title) VALUES (?, ?)", (author_id, title)).lastrowid


def add_notification(db, member_id, kind, topic_id, text, now):
    return db.execute("INSERT INTO notifications (member_id, kind, topic_id, text, created_at) VALUES (?, ?, ?, ?, ?)",
                      (member_id, kind, topic_id, text, now)).lastrowid


def reply(db, topic_id, author_id, body, now):
    """Reply to a topic; its author is notified."""
    reply_id = db.execute("INSERT INTO replies (topic_id, author_id, body) VALUES (?, ?, ?)",
                          (topic_id, author_id, body)).lastrowid
    owner, title = db.execute("SELECT author_id, title FROM topics WHERE id = ?", (topic_id,)).fetchone()
    if owner != author_id:
        add_notification(db, owner, "reply", topic_id, "%s replied to %s" % (member_name(db, author_id), title), now)
    return reply_id


def notifications(db, member_id):
    """Unread notifications, newest first."""
    rows = db.execute("SELECT id, kind, topic_id, text FROM notifications WHERE member_id = ? AND read = 0 "
                      "ORDER BY id DESC", (member_id,))
    return [dict(zip(("id", "kind", "topic_id", "text"), r)) for r in rows]


def mark_read(db, member_id):
    db.execute("UPDATE notifications SET read = 1 WHERE member_id = ?", (member_id,))


def send_private_message(db, sender_id, recipient_id, body, now):
    today = db.execute("SELECT COUNT(*) FROM private_messages WHERE sender_id = ? AND substr(sent_at, 1, 10) = ?",
                       (sender_id, now[:10])).fetchone()[0]
    if today >= MESSAGES_PER_DAY:
        raise ValueError("You have reached today's limit for messages")
    return db.execute("INSERT INTO private_messages (sender_id, recipient_id, body, sent_at) VALUES (?, ?, ?, ?)",
                      (sender_id, recipient_id, body, now)).lastrowid


def share_options(db, topic_id):
    """What the share window of a topic offers."""
    title = db.execute("SELECT title FROM topics WHERE id = ?", (topic_id,)).fetchone()[0]
    link = "https://forum.example.com/t/%d" % topic_id
    return {"link": link, "email": "mailto:?subject=%s&body=%s" % (title.replace(" ", "%20"), link)}


def notify_people(db, topic_id, sender_id, member_ids, now, note=""):
    """Notify the people picked in the share window about a topic. Returns the ids notified.

    The notification says who sent it, with their note. Nobody hears about the same topic twice
    from the same sender, and a sender can reach SHARES_PER_DAY people a day."""
    title = db.execute("SELECT title FROM topics WHERE id = ?", (topic_id,)).fetchone()[0]
    text = "%s wants you to see %s" % (member_name(db, sender_id), title) + (": " + note if note else "")
    left = SHARES_PER_DAY - db.execute("SELECT COUNT(*) FROM shares WHERE sender_id = ? AND substr(shared_at, 1, 10) = ?",
                                       (sender_id, now[:10])).fetchone()[0]
    notified = []
    for member_id in dict.fromkeys(member_ids):
        told = db.execute("SELECT 1 FROM shares WHERE topic_id = ? AND sender_id = ? AND member_id = ?",
                          (topic_id, sender_id, member_id)).fetchone()
        if member_id == sender_id or told or len(notified) >= left:
            continue
        add_notification(db, member_id, "share", topic_id, text, now)
        db.execute("INSERT INTO shares VALUES (?, ?, ?, ?)", (topic_id, sender_id, member_id, now))
        notified.append(member_id)
    return notified
