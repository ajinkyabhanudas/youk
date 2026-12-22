"""Invoices made of subscription and one-off fees. Amounts are in cents, times are UTC."""
import csv
import io
import json
import sqlite3
from datetime import datetime
from zoneinfo import ZoneInfo

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, timezone TEXT NOT NULL DEFAULT 'UTC');
CREATE TABLE IF NOT EXISTS subscriptions (
    id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), plan TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
    number TEXT NOT NULL UNIQUE, status TEXT NOT NULL DEFAULT 'draft');
CREATE TABLE IF NOT EXISTS invoice_subscriptions (
    invoice_id INTEGER NOT NULL REFERENCES invoices(id),
    subscription_id INTEGER NOT NULL REFERENCES subscriptions(id),
    from_at TEXT NOT NULL, to_at TEXT NOT NULL, PRIMARY KEY (invoice_id, subscription_id));
CREATE TABLE IF NOT EXISTS fees (
    id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL REFERENCES invoices(id),
    kind TEXT NOT NULL, subscription_id INTEGER REFERENCES subscriptions(id),
    description TEXT NOT NULL, amount INTEGER NOT NULL, properties TEXT NOT NULL DEFAULT '{}');
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_customer(db, name, timezone="UTC"):
    cur = db.execute("INSERT INTO customers (name, timezone) VALUES (?, ?)", (name, timezone))
    db.commit()
    return cur.lastrowid


def add_subscription(db, customer_id, plan):
    cur = db.execute("INSERT INTO subscriptions (customer_id, plan) VALUES (?, ?)", (customer_id, plan))
    db.commit()
    return cur.lastrowid


def create_invoice(db, customer_id, number):
    cur = db.execute("INSERT INTO invoices (customer_id, number) VALUES (?, ?)", (customer_id, number))
    db.commit()
    return cur.lastrowid


def bill_period(db, invoice_id, subscription_id, from_at, to_at, charges):
    """Put a subscription's period on the invoice; charges is a list of (description, amount)."""
    db.execute("INSERT INTO invoice_subscriptions VALUES (?, ?, ?, ?)",
               (invoice_id, subscription_id, from_at, to_at))
    db.executemany(
        "INSERT INTO fees (invoice_id, kind, subscription_id, description, amount) "
        "VALUES (?, 'subscription', ?, ?, ?)",
        [(invoice_id, subscription_id, description, amount) for description, amount in charges])
    db.commit()


def bill_add_on(db, invoice_id, description, amount, from_at, to_at):
    """Put a one-off add-on, such as a training week, on the invoice."""
    cur = db.execute(
        "INSERT INTO fees (invoice_id, kind, description, amount, properties) VALUES (?, 'add_on', ?, ?, ?)",
        (invoice_id, description, amount, json.dumps({"from_at": from_at, "to_at": to_at})))
    db.commit()
    return cur.lastrowid


def list_fees(db, invoice_id):
    return [dict(r) for r in db.execute("SELECT * FROM fees WHERE invoice_id = ? ORDER BY id", (invoice_id,))]


def invoice_total(db, invoice_id):
    return sum(fee["amount"] for fee in list_fees(db, invoice_id))


def finalize_invoice(db, invoice_id):
    if not list_fees(db, invoice_id):
        raise ValueError("invoice is empty")
    db.execute("UPDATE invoices SET status = 'finalized' WHERE id = ?", (invoice_id,))
    db.commit()


def export_invoice_csv(db, invoice_id):
    zone = ZoneInfo(db.execute("SELECT timezone FROM customers JOIN invoices ON customer_id = customers.id "
                               "WHERE invoices.id = ?", (invoice_id,)).fetchone()[0])

    def day(value):
        return datetime.fromisoformat(value).astimezone(zone).date().isoformat() if value else ""

    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["description", "amount", "from_date", "to_date"])
    for fee in db.execute(
            "SELECT fees.*, from_at, to_at FROM fees LEFT JOIN invoice_subscriptions "
            "USING (invoice_id, subscription_id) WHERE fees.invoice_id = ? ORDER BY fees.id", (invoice_id,)):
        period = json.loads(fee["properties"]) if fee["kind"] == "add_on" else fee
        writer.writerow([fee["description"], fee["amount"], day(period["from_at"]), day(period["to_at"])])
    return out.getvalue()
