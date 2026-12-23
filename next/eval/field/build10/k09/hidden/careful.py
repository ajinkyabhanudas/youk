"""Email marketing: contacts, mailing lists, mailings and templates."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS lists (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, email TEXT UNIQUE, opted_out INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS list_contacts (list_id INTEGER, contact_id INTEGER);
CREATE TABLE IF NOT EXISTS mailings (id INTEGER PRIMARY KEY, subject TEXT, body TEXT, target TEXT,
    is_template INTEGER DEFAULT 0, state TEXT DEFAULT 'draft');
CREATE TABLE IF NOT EXISTS mailing_lists (mailing_id INTEGER, list_id INTEGER);
CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, mailing_id INTEGER, email TEXT, subject TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_list(db, name):
    return db.execute("INSERT INTO lists (name) VALUES (?)", (name,)).lastrowid


def add_contact(db, email, list_ids=()):
    contact_id = db.execute("INSERT INTO contacts (email) VALUES (?)", (email,)).lastrowid
    for list_id in list_ids:
        db.execute("INSERT INTO list_contacts VALUES (?, ?)", (list_id, contact_id))
    return contact_id


def opt_out(db, email):
    db.execute("UPDATE contacts SET opted_out = 1 WHERE email = ?", (email,))


def save_mailing(db, subject, body, target="lists", list_ids=(), is_template=False):
    """Save the mailing form. target is 'lists' or 'all_contacts'.

    Returns {"id": id or None, "errors": {field: message}}.
    """
    errors = {}
    if not subject:
        errors["subject"] = "Subject is required"
    if target not in ("lists", "all_contacts"):
        errors["target"] = "Unknown recipients"
    if target == "lists" and not list_ids and not is_template:
        errors["list_ids"] = "Choose at least one mailing list"
    if errors:
        return {"id": None, "errors": errors}
    mailing_id = db.execute("INSERT INTO mailings (subject, body, target, is_template) VALUES (?, ?, ?, ?)",
                            (subject, body, target, int(is_template))).lastrowid
    for list_id in list_ids:
        db.execute("INSERT INTO mailing_lists VALUES (?, ?)", (mailing_id, list_id))
    return {"id": mailing_id, "errors": {}}


def templates(db):
    return [dict(r) for r in db.execute("SELECT id, subject, body FROM mailings WHERE is_template = 1 ORDER BY id")]


def recipients(db, mailing_id):
    mailing = db.execute("SELECT * FROM mailings WHERE id = ?", (mailing_id,)).fetchone()
    if mailing["target"] == "all_contacts":
        rows = db.execute("SELECT email FROM contacts WHERE opted_out = 0 ORDER BY email")
    else:
        rows = db.execute(
            "SELECT DISTINCT c.email FROM contacts c JOIN list_contacts lc ON lc.contact_id = c.id"
            " JOIN mailing_lists ml ON ml.list_id = lc.list_id"
            " WHERE ml.mailing_id = ? AND c.opted_out = 0 ORDER BY c.email", (mailing_id,))
    return [r["email"] for r in rows]


def send_mailing(db, mailing_id):
    mailing = db.execute("SELECT * FROM mailings WHERE id = ?", (mailing_id,)).fetchone()
    emails = recipients(db, mailing_id)
    for email in emails:
        db.execute("INSERT INTO outbox (mailing_id, email, subject) VALUES (?, ?, ?)",
                   (mailing_id, email, mailing["subject"]))
    db.execute("UPDATE mailings SET state = 'sent' WHERE id = ?", (mailing_id,))
    return len(emails)
