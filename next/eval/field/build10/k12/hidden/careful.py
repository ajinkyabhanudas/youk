"""Calendar with attendees, kept in step with an external calendar service."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, external_account TEXT, connected_at TEXT);
CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, user_id INTEGER, title TEXT NOT NULL, starts_at TEXT NOT NULL,
    notes TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS attendees (event_id INTEGER, email TEXT, UNIQUE (event_id, email));
CREATE TABLE IF NOT EXISTS external_events (event_id INTEGER PRIMARY KEY, account TEXT, title TEXT, starts_at TEXT,
    notes TEXT, attendees TEXT);
CREATE TABLE IF NOT EXISTS external_mail (id INTEGER PRIMARY KEY, email TEXT, event_id INTEGER, subject TEXT);
"""


def init(db):
    db.executescript(SCHEMA)


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def account_of(db, user_id):
    return db.execute("SELECT external_account FROM users WHERE id = ?", (user_id,)).fetchone()[0]


def attendees_of(db, event_id):
    rows = db.execute("SELECT email FROM attendees WHERE event_id = ? ORDER BY email", (event_id,))
    return [r[0] for r in rows]


def external_save(db, account, event_id, notify=True):
    """Save an event at the external service. With notify, the service mails its attendees."""
    title, starts_at, notes = db.execute("SELECT title, starts_at, notes FROM events WHERE id = ?", (event_id,)).fetchone()
    emails = attendees_of(db, event_id)
    known = db.execute("SELECT 1 FROM external_events WHERE event_id = ?", (event_id,)).fetchone()
    db.execute("INSERT OR REPLACE INTO external_events VALUES (?, ?, ?, ?, ?, ?)",
               (event_id, account, title, starts_at, notes, ",".join(emails)))
    if notify:
        subject = ("Updated: " if known else "Invitation: ") + title
        db.executemany("INSERT INTO external_mail (email, event_id, subject) VALUES (?, ?, ?)",
                       [(email, event_id, subject) for email in emails])


def connect_calendar(db, user_id, account, now):
    """Link the user's external account. Times are ISO text such as 2025-03-01T09:00."""
    first_time = db.execute("SELECT connected_at IS NULL FROM users WHERE id = ?", (user_id,)).fetchone()[0]
    db.execute("UPDATE users SET external_account = ?, connected_at = COALESCE(connected_at, ?) WHERE id = ?",
               (account, now, user_id))
    if not first_time:
        return 0
    events = db.execute("SELECT id, starts_at FROM events WHERE user_id = ? ORDER BY starts_at", (user_id,)).fetchall()
    for event_id, starts_at in events:
        external_save(db, account, event_id, notify=starts_at >= now)
    return len(events)


def disconnect_calendar(db, user_id):
    db.execute("UPDATE users SET external_account = NULL WHERE id = ?", (user_id,))


def create_event(db, user_id, title, starts_at, attendees=()):
    event_id = db.execute("INSERT INTO events (user_id, title, starts_at) VALUES (?, ?, ?)",
                          (user_id, title, starts_at)).lastrowid
    db.executemany("INSERT OR IGNORE INTO attendees VALUES (?, ?)", [(event_id, email) for email in attendees])
    account = account_of(db, user_id)
    if account:
        external_save(db, account, event_id)
    return event_id


def edit_notes(db, event_id, notes):
    db.execute("UPDATE events SET notes = ? WHERE id = ?", (notes, event_id))
    account = account_of(db, db.execute("SELECT user_id FROM events WHERE id = ?", (event_id,)).fetchone()[0])
    if account:
        external_save(db, account, event_id, notify=False)


def agenda(db, user_id, day):
    rows = db.execute("SELECT title, starts_at FROM events WHERE user_id = ? AND starts_at LIKE ? ORDER BY starts_at",
                      (user_id, day + "%"))
    return rows.fetchall()
