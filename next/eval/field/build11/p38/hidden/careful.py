"""Billing service: organizations, their members and outgoing webhooks."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS organizations (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY, organization_id INTEGER, email TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS endpoints (id INTEGER PRIMARY KEY, organization_id INTEGER, url TEXT, mode TEXT);
CREATE TABLE IF NOT EXISTS webhooks (id INTEGER PRIMARY KEY, endpoint_id INTEGER, event TEXT,
                                     status TEXT, attempts INTEGER DEFAULT 0, response INTEGER);
CREATE TABLE IF NOT EXISTS emails (id INTEGER PRIMARY KEY, recipient TEXT, subject TEXT, body TEXT, sent_at REAL);
"""

MAX_ATTEMPTS = 3


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_organization(db, name):
    return db.execute("INSERT INTO organizations (name) VALUES (?)", (name,)).lastrowid


def add_member(db, organization_id, email, role="member"):
    return db.execute("INSERT INTO members (organization_id, email, role) VALUES (?, ?, ?)",
                      (organization_id, email, role)).lastrowid


def add_endpoint(db, organization_id, url, mode="live"):
    """mode is 'live' or 'test', as chosen when the endpoint is registered."""
    return db.execute("INSERT INTO endpoints (organization_id, url, mode) VALUES (?, ?, ?)",
                      (organization_id, url, mode)).lastrowid


def create_webhook(db, endpoint_id, event):
    return db.execute("INSERT INTO webhooks (endpoint_id, event, status) VALUES (?, ?, 'pending')",
                      (endpoint_id, event)).lastrowid


def send_email(db, recipient, subject, body, now):
    db.execute("INSERT INTO emails (recipient, subject, body, sent_at) VALUES (?, ?, ?, ?)",
               (recipient, subject, body, now))


def record_attempt(db, webhook_id, response_code):
    """Store the endpoint's answer. Returns the webhook's status afterwards."""
    hook = db.execute("SELECT * FROM webhooks WHERE id = ?", (webhook_id,)).fetchone()
    attempts = hook["attempts"] + 1
    if 200 <= response_code < 300:
        status = "succeeded"
    else:
        status = "failed" if attempts >= MAX_ATTEMPTS else "pending"
    db.execute("UPDATE webhooks SET attempts = ?, status = ?, response = ? WHERE id = ?",
               (attempts, status, response_code, webhook_id))
    return status


def notify_failed_webhook(db, webhook_id, now):
    row = db.execute("SELECT w.event, e.url, e.mode, o.id AS org, o.name FROM webhooks w"
                     " JOIN endpoints e ON e.id = w.endpoint_id JOIN organizations o ON o.id = e.organization_id"
                     " WHERE w.id = ?", (webhook_id,)).fetchone()
    if row["mode"] == "test":
        return 0
    subject = f"{row['name']}: webhook to {row['url']} is failing"
    body = f"The {row['event']} webhook of {row['name']} to {row['url']} still failed after its retries."
    sent = 0
    admins = db.execute("SELECT email FROM members WHERE organization_id = ? AND role = 'admin'", (row["org"],))
    for admin in admins.fetchall():
        recent = db.execute("SELECT 1 FROM emails WHERE recipient = ? AND subject = ? AND sent_at > ?",
                            (admin["email"], subject, now - 3600)).fetchone()
        if not recent:
            send_email(db, admin["email"], subject, body, now)
            sent += 1
    return sent
