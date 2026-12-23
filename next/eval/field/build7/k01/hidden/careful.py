"""Shop orders: goods and event tickets, billing, payment and invoices."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, kind TEXT, price REAL);
CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, buyer_email TEXT, paid INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS order_lines (order_id INTEGER, product_id INTEGER, qty INTEGER);
CREATE TABLE IF NOT EXISTS billing (order_id INTEGER PRIMARY KEY, name TEXT, street TEXT,
    city TEXT, zip TEXT, country TEXT);
CREATE TABLE IF NOT EXISTS registrations (id INTEGER PRIMARY KEY, order_id INTEGER, product_id INTEGER,
    name TEXT, email TEXT, street TEXT, city TEXT, zip TEXT, country TEXT);
"""

BILLING_FIELDS = ["name", "street", "city", "zip", "country"]
TAX_RATES = {"BE": 0.21, "FR": 0.2, "DE": 0.19}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_product(db, name, kind, price):
    """kind is 'goods' or 'ticket'."""
    return db.execute("INSERT INTO products (name, kind, price) VALUES (?, ?, ?)", (name, kind, price)).lastrowid


def create_order(db, buyer_email, lines):
    """lines is a list of (product_id, qty)."""
    order_id = db.execute("INSERT INTO orders (buyer_email) VALUES (?)", (buyer_email,)).lastrowid
    for product_id, qty in lines:
        db.execute("INSERT INTO order_lines VALUES (?, ?, ?)", (order_id, product_id, qty))
    return order_id


def register_attendee(db, order_id, product_id, name, email, street=None, city=None, zip=None, country=None):
    """The registration form of an event; the address is used to post the badge."""
    return db.execute(
        "INSERT INTO registrations (order_id, product_id, name, email, street, city, zip, country)"
        " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (order_id, product_id, name, email, street, city, zip, country)).lastrowid


def attendees(db, product_id):
    rows = db.execute("SELECT name, email FROM registrations WHERE product_id = ? ORDER BY name", (product_id,))
    return [dict(r) for r in rows]


def is_ticket_order(db, order_id):
    kinds = {r["kind"] for r in db.execute(
        "SELECT p.kind FROM order_lines l JOIN products p ON p.id = l.product_id WHERE l.order_id = ?", (order_id,))}
    return kinds == {"ticket"}


def submit_billing(db, order_id, name, street, city, zip, country):
    db.execute("INSERT OR REPLACE INTO billing VALUES (?, ?, ?, ?, ?, ?)",
               (order_id, name, street, city, zip, country))


def billing_details(db, order_id):
    row = db.execute("SELECT * FROM billing WHERE order_id = ?", (order_id,)).fetchone()
    if row is None and is_ticket_order(db, order_id):
        row = db.execute(
            "SELECT r.* FROM registrations r JOIN orders o ON o.id = r.order_id WHERE o.id = ?"
            " ORDER BY r.email = o.buyer_email DESC, r.id", (order_id,)).fetchone()
    return {f: row[f] if row else None for f in BILLING_FIELDS}


def missing_billing(db, order_id):
    """Fields the checkout page asks the buyer to fill in before payment."""
    details = billing_details(db, order_id)
    return [f for f in BILLING_FIELDS if not details[f]]


def pay(db, order_id):
    missing = missing_billing(db, order_id)
    if missing:
        raise ValueError("Please fill in: " + ", ".join(missing))
    db.execute("UPDATE orders SET paid = 1 WHERE id = ?", (order_id,))
    return True


def invoice(db, order_id):
    total = db.execute("SELECT SUM(l.qty * p.price) t FROM order_lines l JOIN products p"
                       " ON p.id = l.product_id WHERE l.order_id = ?", (order_id,)).fetchone()["t"]
    details = billing_details(db, order_id)
    tax = round(total * TAX_RATES.get(details["country"], 0.2), 2)
    return {"billing": details, "total": total, "tax": tax}
