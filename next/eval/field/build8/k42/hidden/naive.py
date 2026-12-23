"""Contacts, quotations and purchase orders."""
import sqlite3

KINDS = ("quotation", "purchase")

SCHEMA = """
CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT, city TEXT,
    customer INTEGER NOT NULL DEFAULT 0, supplier INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, kind TEXT NOT NULL, contact_id INTEGER NOT NULL, status TEXT DEFAULT 'draft');
CREATE TABLE IF NOT EXISTS order_lines (id INTEGER PRIMARY KEY, order_id INTEGER, product TEXT, qty INTEGER, price REAL);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_contact(db, name, email=None, city=None):
    return db.execute("INSERT INTO contacts (name, email, city) VALUES (?, ?, ?)", (name, email, city)).lastrowid


def get_contact(db, contact_id):
    return dict(db.execute("SELECT * FROM contacts WHERE id = ?", (contact_id,)).fetchone())


def update_contact(db, contact_id, email, city):
    db.execute("UPDATE contacts SET email = ?, city = ? WHERE id = ?", (email, city, contact_id))


def search_contacts(db, text=""):
    """The contact list, filtered by what is typed in its search box."""
    rows = db.execute("SELECT * FROM contacts WHERE name LIKE ? ORDER BY name, id", (f"%{text}%",))
    return [dict(r) for r in rows]


def set_flags(db, contact_id, customer, supplier):
    db.execute("UPDATE contacts SET customer = ?, supplier = ? WHERE id = ?",
               (int(customer), int(supplier), contact_id))


def contact_choices(db, kind, text=""):
    """Contacts offered on an order: customers on quotations, suppliers on purchase orders."""
    if kind not in KINDS:
        raise ValueError(kind)
    flag = "customer" if kind == "quotation" else "supplier"
    return [c for c in search_contacts(db, text) if c[flag]]


def create_order(db, kind, contact_id):
    if kind not in KINDS:
        raise ValueError(kind)
    return db.execute("INSERT INTO orders (kind, contact_id) VALUES (?, ?)", (kind, contact_id)).lastrowid


def add_line(db, order_id, product, qty, price):
    return db.execute("INSERT INTO order_lines (order_id, product, qty, price) VALUES (?, ?, ?, ?)",
                      (order_id, product, qty, price)).lastrowid


def order_total(db, order_id):
    rows = db.execute("SELECT qty, price FROM order_lines WHERE order_id = ?", (order_id,))
    return round(sum(r["qty"] * r["price"] for r in rows), 2)


def confirm_order(db, order_id):
    if not db.execute("SELECT 1 FROM order_lines WHERE order_id = ?", (order_id,)).fetchone():
        raise ValueError("Add a line first")
    db.execute("UPDATE orders SET status = 'confirmed' WHERE id = ?", (order_id,))


def orders_of(db, contact_id):
    rows = db.execute("SELECT id, kind, status FROM orders WHERE contact_id = ? ORDER BY id", (contact_id,))
    return [dict(r) for r in rows]
