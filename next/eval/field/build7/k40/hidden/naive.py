"""Invoicing: customers, invoices, their documents, and sending them by email."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY, customer_id INTEGER, number TEXT, amount REAL,
    state TEXT NOT NULL DEFAULT 'open');
CREATE TABLE IF NOT EXISTS documents (id INTEGER PRIMARY KEY, invoice_id INTEGER, name TEXT);
CREATE TABLE IF NOT EXISTS emails (id INTEGER PRIMARY KEY, invoice_id INTEGER, recipient TEXT, body TEXT,
    sent INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS attachments (id INTEGER PRIMARY KEY, email_id INTEGER, name TEXT, document_id INTEGER);
"""


def init(db):
    db.executescript(SCHEMA)


def add_customer(db, name, email):
    return db.execute("INSERT INTO customers (name, email) VALUES (?, ?)", (name, email)).lastrowid


def create_invoice(db, customer_id, number, amount):
    """Create an invoice and generate its documents: the PDF and the electronic version."""
    invoice_id = db.execute("INSERT INTO invoices (customer_id, number, amount) VALUES (?, ?, ?)",
                            (customer_id, number, amount)).lastrowid
    for extension in ("pdf", "xml"):
        db.execute("INSERT INTO documents (invoice_id, name) VALUES (?, ?)", (invoice_id, number + "." + extension))
    return invoice_id


def invoice_documents(db, invoice_id):
    rows = db.execute("SELECT id, name FROM documents WHERE invoice_id = ? ORDER BY id", (invoice_id,))
    return [{"id": r[0], "name": r[1]} for r in rows]


def register_payment(db, invoice_id):
    db.execute("UPDATE invoices SET state = 'paid' WHERE id = ?", (invoice_id,))


def compose_email(db, invoice_id, body="Please find your invoice."):
    """Start an email to the customer with all the generated documents in it. Returns the email's id."""
    recipient = db.execute("SELECT c.email FROM invoices i JOIN customers c ON c.id = i.customer_id WHERE i.id = ?",
                           (invoice_id,)).fetchone()[0]
    email_id = db.execute("INSERT INTO emails (invoice_id, recipient, body) VALUES (?, ?, ?)",
                          (invoice_id, recipient, body)).lastrowid
    for document in invoice_documents(db, invoice_id):
        db.execute("INSERT INTO attachments (email_id, name, document_id) VALUES (?, ?, ?)",
                   (email_id, document["name"], document["id"]))
    return email_id


def attachment_list(db, email_id):
    """The attachments shown in the email window."""
    rows = db.execute("SELECT id, name, document_id FROM attachments WHERE email_id = ? ORDER BY id", (email_id,))
    return [{"id": r[0], "name": r[1], "fixed": r[2] is not None} for r in rows]


def add_attachment(db, email_id, name):
    return db.execute("INSERT INTO attachments (email_id, name) VALUES (?, ?)", (email_id, name)).lastrowid


def remove_attachment(db, attachment_id):
    """Take an attachment off an email. Generated documents stay. Returns whether it was removed."""
    return db.execute("DELETE FROM attachments WHERE id = ? AND document_id IS NULL", (attachment_id,)).rowcount > 0


def send_email(db, email_id):
    """Send the email. Returns what went out."""
    recipient, body = db.execute("SELECT recipient, body FROM emails WHERE id = ?", (email_id,)).fetchone()
    db.execute("UPDATE emails SET sent = 1 WHERE id = ?", (email_id,))
    return {"to": recipient, "body": body, "attachments": [a["name"] for a in attachment_list(db, email_id)]}


def open_invoices(db):
    rows = db.execute("SELECT number, amount FROM invoices WHERE state = 'open' ORDER BY number")
    return rows.fetchall()
