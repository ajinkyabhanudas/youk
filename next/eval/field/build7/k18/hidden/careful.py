"""Invoices and how they reach customers."""
import sqlite3

CHANNELS = ("email", "post", "network", "download")

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT, address TEXT, network_id TEXT);
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY, number TEXT UNIQUE, customer_id INTEGER, amount REAL, status TEXT DEFAULT 'open');
CREATE TABLE IF NOT EXISTS deliveries (
    id INTEGER PRIMARY KEY, invoice_id INTEGER, channel TEXT, recipient TEXT, text TEXT);
CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, invoice_id INTEGER, amount REAL);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_customer(db, name, email=None, address=None, network_id=None):
    return db.execute("INSERT INTO customers (name, email, address, network_id) VALUES (?, ?, ?, ?)",
                      (name, email, address, network_id)).lastrowid


def create_invoice(db, customer_id, amount):
    count = db.execute("SELECT COUNT(*) FROM invoices").fetchone()[0]
    return db.execute("INSERT INTO invoices (number, customer_id, amount) VALUES (?, ?, ?)",
                      (f"INV-{count + 1:04d}", customer_id, amount)).lastrowid


def get_invoice(db, invoice_id):
    return db.execute(
        "SELECT i.*, c.name AS customer, c.email, c.address, c.network_id FROM invoices i"
        " JOIN customers c ON c.id = i.customer_id WHERE i.id = ?", (invoice_id,)).fetchone()


def recipient_for(invoice, channel):
    """Where the invoice goes on this channel, or None when the channel cannot be used."""
    if channel == "download":
        return "you"
    return invoice[{"email": "email", "post": "address", "network": "network_id"}[channel]]


def deliver(db, invoice_id, channel):
    """Send the invoice out; returns the delivery id. "download" saves it for the user, not the customer."""
    invoice = get_invoice(db, invoice_id)
    recipient = recipient_for(invoice, channel)
    if not recipient:
        raise ValueError(f"{invoice['customer']} cannot be reached by {channel}")
    text = f"Invoice {invoice['number']} for {invoice['customer']}: please pay {invoice['amount']:.2f}"
    earlier = [d["channel"] for d in deliveries(db, invoice_id) if d["channel"] != "download"]
    if earlier and channel != "download":
        text += f"\nCopy of the invoice already sent to you by {earlier[0]}. Please pay it only once."
    return db.execute("INSERT INTO deliveries (invoice_id, channel, recipient, text) VALUES (?, ?, ?, ?)",
                      (invoice_id, channel, recipient, text)).lastrowid


def send_step(db, invoice_id):
    """The channel checkboxes for sending this invoice."""
    invoice = get_invoice(db, invoice_id)
    return [{"channel": c, "recipient": recipient_for(invoice, c)} for c in CHANNELS if recipient_for(invoice, c)]


def send_invoice(db, invoice_id, channels):
    """Send through every ticked channel; returns the delivery ids."""
    available = [o["channel"] for o in send_step(db, invoice_id)]
    if not channels:
        raise ValueError("Tick at least one channel")
    for channel in channels:
        if channel not in available:
            raise ValueError(f"{channel} is not available for this invoice")
    return [deliver(db, invoice_id, c) for c in CHANNELS if c in channels]


def record_payment(db, invoice_id, amount):
    db.execute("INSERT INTO payments (invoice_id, amount) VALUES (?, ?)", (invoice_id, amount))
    paid = db.execute("SELECT SUM(amount) FROM payments WHERE invoice_id = ?", (invoice_id,)).fetchone()[0]
    if paid >= get_invoice(db, invoice_id)["amount"]:
        db.execute("UPDATE invoices SET status = 'paid' WHERE id = ?", (invoice_id,))


def deliveries(db, invoice_id):
    return [dict(r) for r in db.execute("SELECT * FROM deliveries WHERE invoice_id = ? ORDER BY id", (invoice_id,))]
