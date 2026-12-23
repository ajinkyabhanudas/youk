"""Web front end: request routing, access log and error reports to administrators."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS admins (id INTEGER PRIMARY KEY, email TEXT);
CREATE TABLE IF NOT EXISTS pages (path TEXT PRIMARY KEY, body TEXT);
CREATE TABLE IF NOT EXISTS access_log (id INTEGER PRIMARY KEY, host TEXT, path TEXT, status INTEGER, at TEXT);
CREATE TABLE IF NOT EXISTS error_log (id INTEGER PRIMARY KEY, message TEXT, at TEXT);
CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, recipient TEXT, subject TEXT, body TEXT, at TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def set_setting(db, name, value):
    db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, value))


def setting(db, name, default=None):
    row = db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
    return row["value"] if row else default


def add_admin(db, email):
    db.execute("INSERT INTO admins (email) VALUES (?)", (email,))


def add_page(db, path, body):
    db.execute("INSERT OR REPLACE INTO pages VALUES (?, ?)", (path, body))


def send_email(db, recipient, subject, body, now):
    db.execute("INSERT INTO outbox (recipient, subject, body, at) VALUES (?, ?, ?, ?)",
               (recipient, subject, body, now))


def report_error(db, message, now):
    """Record a server error and email it to every administrator."""
    db.execute("INSERT INTO error_log (message, at) VALUES (?, ?)", (message, now))
    for row in db.execute("SELECT email FROM admins").fetchall():
        send_email(db, row["email"], "Server error", message, now)


def serve(db, host, path, now):
    """Answer one request with (status, body). Times are strings like "2023-01-05 09:00"."""
    if host not in setting(db, "allowed_hosts", "").split(","):
        status, body = 400, "Bad request"
        report_unknown_host(db, host, path, now)
    else:
        row = db.execute("SELECT body FROM pages WHERE path = ?", (path,)).fetchone()
        status, body = (200, row["body"]) if row else (404, "Not found")
    db.execute("INSERT INTO access_log (host, path, status, at) VALUES (?, ?, ?, ?)", (host, path, status, now))
    return status, body


def report_unknown_host(db, host, path, now):
    message = f"Request for unrecognised host {host!r} ({path})"
    if setting(db, "unknown_host_emailed") == now[:10]:
        db.execute("INSERT INTO error_log (message, at) VALUES (?, ?)", (message, now))
        return
    set_setting(db, "unknown_host_emailed", now[:10])
    report_error(db, message + ". Further ones today are only logged.", now)
