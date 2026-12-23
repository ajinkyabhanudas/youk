"""Customer invoices, payments and the ledger of a small company."""
import sqlite3

SCHEMA = """
CREATE TABLE company (id INTEGER PRIMARY KEY, name TEXT, bank_account TEXT, default_account TEXT);
CREATE TABLE customers (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE payment_methods (id INTEGER PRIMARY KEY, name TEXT NOT NULL, outstanding_account TEXT);
CREATE TABLE invoices (
    id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, amount REAL NOT NULL, state TEXT NOT NULL DEFAULT 'open');
CREATE TABLE payments (
    id INTEGER PRIMARY KEY, invoice_id INTEGER NOT NULL, method_id INTEGER NOT NULL, amount REAL NOT NULL);
CREATE TABLE bank_lines (id INTEGER PRIMARY KEY, label TEXT, amount REAL NOT NULL, payment_id INTEGER);
CREATE TABLE entries (
    id INTEGER PRIMARY KEY, label TEXT NOT NULL, account TEXT NOT NULL, customer_id INTEGER,
    payment_id INTEGER, debit REAL NOT NULL DEFAULT 0, credit REAL NOT NULL DEFAULT 0);
"""
RECEIVABLE = "121000 Receivable"
INCOME = "400000 Sales"


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.execute("INSERT INTO company (id, name, bank_account, default_account)"
               " VALUES (1, 'My Company', '101401 Bank', '101402 Outstanding payments')")
    return db


def add_customer(db, name):
    return db.execute("INSERT INTO customers (name) VALUES (?)", (name,)).lastrowid


def add_payment_method(db, name, outstanding_account=None):
    return db.execute("INSERT INTO payment_methods (name, outstanding_account) VALUES (?, ?)",
                      (name, outstanding_account)).lastrowid


def post(db, label, account, debit=0, credit=0, customer_id=None, payment_id=None):
    return db.execute("INSERT INTO entries (label, account, debit, credit, customer_id, payment_id)"
                      " VALUES (?, ?, ?, ?, ?, ?)",
                      (label, account, debit, credit, customer_id, payment_id)).lastrowid


def create_invoice(db, customer_id, amount):
    invoice_id = db.execute("INSERT INTO invoices (customer_id, amount) VALUES (?, ?)",
                            (customer_id, amount)).lastrowid
    post(db, f"Invoice {invoice_id}", RECEIVABLE, debit=amount, customer_id=customer_id)
    post(db, f"Invoice {invoice_id}", INCOME, credit=amount)
    return invoice_id


def outstanding_account(db, method_id):
    """The method's own outstanding account, or else the company's default one."""
    method = db.execute("SELECT outstanding_account FROM payment_methods WHERE id = ?", (method_id,)).fetchone()
    company = db.execute("SELECT default_account FROM company WHERE id = 1").fetchone()
    return method["outstanding_account"] or company["default_account"]


def register_payment(db, invoice_id, method_id, amount):
    """Record that the customer paid; the invoice is paid once the full amount is in."""
    payment_id = db.execute("INSERT INTO payments (invoice_id, method_id, amount) VALUES (?, ?, ?)",
                            (invoice_id, method_id, amount)).lastrowid
    db.execute("UPDATE invoices SET state = 'paid' WHERE id = ? AND amount <="
               " (SELECT SUM(amount) FROM payments WHERE invoice_id = ?)", (invoice_id, invoice_id))
    customer_id = db.execute("SELECT customer_id FROM invoices WHERE id = ?", (invoice_id,)).fetchone()[0]
    label = f"Payment {payment_id}"
    post(db, label, outstanding_account(db, method_id), debit=amount, payment_id=payment_id)
    post(db, label, RECEIVABLE, credit=amount, customer_id=customer_id, payment_id=payment_id)
    return payment_id


def import_bank_line(db, label, amount):
    return db.execute("INSERT INTO bank_lines (label, amount) VALUES (?, ?)", (label, amount)).lastrowid


def customer_ledger(db, customer_id):
    """Every ledger entry of a customer, oldest first."""
    return [dict(r) for r in db.execute("SELECT * FROM entries WHERE customer_id = ? ORDER BY id", (customer_id,))]


def payment_entry(db, payment_id):
    row = db.execute("SELECT account, debit AS amount FROM entries WHERE payment_id = ? AND debit > 0"
                     " ORDER BY id LIMIT 1", (payment_id,)).fetchone()
    return dict(row) if row else None


def match_bank_line(db, line_id, payment_id):
    """Link a bank line to a payment and clear the outstanding account."""
    line = db.execute("SELECT * FROM bank_lines WHERE id = ?", (line_id,)).fetchone()
    entry = payment_entry(db, payment_id)
    if line is None or entry is None:
        raise ValueError("no such bank line or payment")
    if line["payment_id"] is not None:
        raise ValueError("bank line is already matched")
    bank = db.execute("SELECT bank_account FROM company WHERE id = 1").fetchone()["bank_account"]
    post(db, line["label"], bank, debit=line["amount"], payment_id=payment_id)
    post(db, line["label"], entry["account"], credit=line["amount"], payment_id=payment_id)
    db.execute("UPDATE bank_lines SET payment_id = ? WHERE id = ?", (payment_id, line_id))
    return True
