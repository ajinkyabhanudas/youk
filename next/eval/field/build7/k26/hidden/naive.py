"""Point of sale: tills, orders and products."""
import sqlite3

OPTIONS = {"print_receipt": True, "cash_drawer": False, "barcode_scanner": False}
RULES = (("Customer cards", "042", "customer"), ("Products", "", "product"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS tills (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS till_options (till_id INTEGER, key TEXT, value INTEGER, PRIMARY KEY (till_id, key));
CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT, price REAL, barcode TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS barcode_rules (id INTEGER PRIMARY KEY, name TEXT, prefix TEXT, kind TEXT);
CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, till_id INTEGER, search_text TEXT DEFAULT '');
CREATE TABLE IF NOT EXISTS order_lines (order_id INTEGER, product_id INTEGER, qty INTEGER, PRIMARY KEY (order_id, product_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    if not db.execute("SELECT 1 FROM barcode_rules").fetchone():
        db.executemany("INSERT INTO barcode_rules (name, prefix, kind) VALUES (?, ?, ?)", RULES)
    return db


def add_till(db, name):
    return db.execute("INSERT INTO tills (name) VALUES (?)", (name,)).lastrowid


def get_option(db, till_id, key):
    row = db.execute("SELECT value FROM till_options WHERE till_id = ? AND key = ?", (till_id, key)).fetchone()
    return bool(row["value"]) if row else OPTIONS[key]


def set_option(db, till_id, key, value):
    if key not in OPTIONS:
        raise KeyError(key)
    db.execute("INSERT OR REPLACE INTO till_options VALUES (?, ?, ?)", (till_id, key, int(value)))


def add_product(db, name, price, barcode=None):
    return db.execute("INSERT INTO products (name, price, barcode) VALUES (?, ?, ?)", (name, price, barcode)).lastrowid


def load_barcode_rules(db):
    return db.execute("SELECT name, prefix, kind FROM barcode_rules ORDER BY LENGTH(prefix) DESC, id").fetchall()


def new_order(db, till_id):
    return db.execute("INSERT INTO orders (till_id) VALUES (?)", (till_id,)).lastrowid


def type_in_search(db, order_id, text):
    """Text from the keyboard lands in the search field; returns the products it finds."""
    db.execute("UPDATE orders SET search_text = ? WHERE id = ?", (text, order_id))
    rows = db.execute("SELECT * FROM products WHERE name LIKE ? OR barcode = ? ORDER BY name", (f"%{text}%", text))
    return [dict(r) for r in rows]


def add_to_order(db, order_id, product_id, qty=1):
    db.execute("INSERT INTO order_lines VALUES (?, ?, ?) ON CONFLICT (order_id, product_id)"
               " DO UPDATE SET qty = qty + excluded.qty", (order_id, product_id, qty))


def scan(db, order_id, code):
    """A scanner read a code; returns the id of the product added to the order, or None."""
    till_id = db.execute("SELECT till_id FROM orders WHERE id = ?", (order_id,)).fetchone()["till_id"]
    rules = load_barcode_rules(db) if get_option(db, till_id, "barcode_scanner") else []
    rule = next((r for r in rules if code.startswith(r["prefix"])), None)
    if rule and rule["kind"] == "product":
        product = db.execute("SELECT id FROM products WHERE barcode = ?", (code,)).fetchone()
        if product:
            add_to_order(db, order_id, product["id"])
            return product["id"]
    type_in_search(db, order_id, code)
    return None


def order_lines(db, order_id):
    rows = db.execute("SELECT p.id AS product_id, p.name, l.qty, p.price FROM order_lines l"
                      " JOIN products p ON p.id = l.product_id WHERE l.order_id = ? ORDER BY l.rowid", (order_id,))
    return [dict(r) for r in rows]


def order_total(db, order_id):
    return round(sum(r["qty"] * r["price"] for r in order_lines(db, order_id)), 2)
