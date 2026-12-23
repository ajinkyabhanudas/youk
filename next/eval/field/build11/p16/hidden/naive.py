"""Team chat: users, direct messages, read state and outgoing email."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, email TEXT, last_active TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, sender_id INTEGER, recipient_id INTEGER,
    content TEXT, sent_at TEXT, read INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, to_email TEXT, subject TEXT, body TEXT, sent_at TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, email):
    return db.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email)).lastrowid


def send_message(db, sender_id, recipient_id, content, now):
    """now is a string like "2023-01-05 09:00"."""
    db.execute("UPDATE users SET last_active = ? WHERE id = ?", (now, sender_id))
    return db.execute("INSERT INTO messages (sender_id, recipient_id, content, sent_at) VALUES (?, ?, ?, ?)",
                      (sender_id, recipient_id, content, now)).lastrowid


def open_conversation(db, user_id, other_id, now):
    db.execute("UPDATE users SET last_active = ? WHERE id = ?", (now, user_id))
    db.execute("UPDATE messages SET read = 1 WHERE recipient_id = ? AND sender_id = ?", (user_id, other_id))


def conversation(db, user_id, other_id):
    rows = db.execute("SELECT content FROM messages WHERE (sender_id = ? AND recipient_id = ?)"
                      " OR (sender_id = ? AND recipient_id = ?) ORDER BY id", (user_id, other_id, other_id, user_id))
    return [r["content"] for r in rows]


def unread(db, user_id):
    rows = db.execute("SELECT * FROM messages WHERE recipient_id = ? AND read = 0 ORDER BY id", (user_id,))
    return [dict(r) for r in rows]


def send_email(db, to_email, subject, body, now):
    db.execute("INSERT INTO outbox (to_email, subject, body, sent_at) VALUES (?, ?, ?, ?)",
               (to_email, subject, body, now))


def send_welcome(db, user_id, now):
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    send_email(db, user["email"], "Welcome", "Hello %s, glad to have you." % user["name"], now)


def send_missed_message_emails(db, now):
    db.execute("CREATE TABLE IF NOT EXISTS missed_mail (message_id INTEGER PRIMARY KEY, user_id INTEGER, day TEXT)")
    sent = 0
    for user in db.execute("SELECT * FROM users").fetchall():
        if db.execute("SELECT 1 FROM missed_mail WHERE user_id = ? AND day = ?", (user["id"], now[:10])).fetchone():
            continue
        new = [m for m in unread(db, user["id"])
               if not db.execute("SELECT 1 FROM missed_mail WHERE message_id = ?", (m["id"],)).fetchone()]
        if not new:
            continue
        send_email(db, user["email"], "You have %d unread message(s)" % len(new),
                   "\n".join(m["content"] for m in new), now)
        for m in new:
            db.execute("INSERT INTO missed_mail VALUES (?, ?, ?)", (m["id"], user["id"], now[:10]))
        sent += 1
    return sent
