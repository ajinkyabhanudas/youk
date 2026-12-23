"""Invoicing: customers, invoices, electronic formats and sending."""
import json
import sqlite3
from xml.sax.saxutils import escape

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (id INTEGER PRIMARY KEY, name TEXT, email TEXT, street TEXT,
    city TEXT, country TEXT, vat TEXT);
CREATE TABLE IF NOT EXISTS invoices (id INTEGER PRIMARY KEY, number TEXT, customer_id INTEGER, amount REAL,
    format TEXT, state TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS documents (invoice_id INTEGER, xml TEXT);
CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, invoice_id INTEGER, email TEXT, files TEXT);
"""

FORMATS = {"ubl": ["street", "city", "country", "vat"], "facturx": ["country", "vat"]}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_customer(db, name, email, street="", city="", country="", vat=""):
    return db.execute("INSERT INTO customers (name, email, street, city, country, vat) VALUES (?, ?, ?, ?, ?, ?)",
                      (name, email, street, city, country, vat)).lastrowid


def create_invoice(db, number, customer_id, amount, format=None):
    """format is the electronic format enabled for the invoice, or None."""
    if format is not None and format not in FORMATS:
        raise ValueError("Unknown format")
    return db.execute("INSERT INTO invoices (number, customer_id, amount, format) VALUES (?, ?, ?, ?)",
                      (number, customer_id, amount, format)).lastrowid


def get_invoice(db, invoice_id):
    return dict(db.execute(
        "SELECT i.id, i.number, i.amount, i.format, i.state, c.name, c.email, c.street, c.city, c.country, c.vat"
        " FROM invoices i JOIN customers c ON c.id = i.customer_id WHERE i.id = ?", (invoice_id,)).fetchone())


def format_checks(invoice):
    """Validation checks of the invoice's electronic format; returns the problems found."""
    return [f"{field} of {invoice['name']} is missing" for field in FORMATS[invoice["format"]] if not invoice[field]]


def render_xml(invoice):
    parts = "".join(f"<{k}>{escape(str(invoice[k]))}</{k}>" for k in ("number", "amount", "name", "country", "vat"))
    return f"<invoice>{parts}</invoice>"


def send_options(db, invoice_id):
    """The boxes of the send step and whether each starts ticked."""
    return {"pdf": True, "xml": bool(get_invoice(db, invoice_id)["format"])}


def send_invoice(db, invoice_id, xml=False):
    """Email the invoice. Returns {"files": [names sent], "errors": [problems]}."""
    invoice = get_invoice(db, invoice_id)
    if not invoice["email"]:
        return {"files": [], "errors": [f"{invoice['name']} has no email address"]}
    files = [invoice["number"] + ".pdf"]
    problems = []
    if xml and invoice["format"]:
        problems = format_checks(invoice)
        if not problems:
            db.execute("INSERT INTO documents VALUES (?, ?)", (invoice_id, render_xml(invoice)))
            files.append(invoice["number"] + ".xml")
    db.execute("INSERT INTO outbox (invoice_id, email, files) VALUES (?, ?, ?)",
               (invoice_id, invoice["email"], json.dumps(files)))
    db.execute("UPDATE invoices SET state = 'sent' WHERE id = ?", (invoice_id,))
    return {"files": files, "errors": [], "warnings": ["XML left out: " + p for p in problems]}


def outbox(db):
    return [{"email": r["email"], "files": json.loads(r["files"])}
            for r in db.execute("SELECT email, files FROM outbox ORDER BY id")]


def open_total(db):
    return db.execute("SELECT COALESCE(SUM(amount), 0) t FROM invoices WHERE state = 'open'").fetchone()["t"]
