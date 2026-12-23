"""Shop admin: orders, the cart page, shipments and stock."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS variants (id INTEGER PRIMARY KEY, name TEXT, price INTEGER, stock INTEGER);
CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, email TEXT, state TEXT DEFAULT 'cart', total INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS line_items (id INTEGER PRIMARY KEY, order_id INTEGER, variant_id INTEGER, quantity INTEGER);
CREATE TABLE IF NOT EXISTS shipments (id INTEGER PRIMARY KEY, order_id INTEGER, state TEXT DEFAULT 'pending');
CREATE TABLE IF NOT EXISTS inventory_units (id INTEGER PRIMARY KEY, shipment_id INTEGER, variant_id INTEGER);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_variant(db, name, price, stock):
    return db.execute("INSERT INTO variants (name, price, stock) VALUES (?, ?, ?)", (name, price, stock)).lastrowid


def create_order(db, email):
    return db.execute("INSERT INTO orders (email) VALUES (?)", (email,)).lastrowid


def update_total(db, order_id):
    db.execute("UPDATE orders SET total = (SELECT COALESCE(SUM(l.quantity * v.price), 0) FROM line_items l"
               " JOIN variants v ON v.id = l.variant_id WHERE l.order_id = ?) WHERE id = ?", (order_id, order_id))


def cart_add_item(db, order_id, variant_id, quantity):
    db.execute("INSERT INTO line_items (order_id, variant_id, quantity) VALUES (?, ?, ?)",
               (order_id, variant_id, quantity))
    update_total(db, order_id)


def create_shipment(db, order_id):
    shipment = db.execute("INSERT INTO shipments (order_id) VALUES (?)", (order_id,)).lastrowid
    for item in db.execute("SELECT * FROM line_items WHERE order_id = ?", (order_id,)).fetchall():
        for _ in range(item["quantity"]):
            db.execute("INSERT INTO inventory_units (shipment_id, variant_id) VALUES (?, ?)",
                       (shipment, item["variant_id"]))
        db.execute("UPDATE variants SET stock = stock - ? WHERE id = ?", (item["quantity"], item["variant_id"]))
    db.execute("UPDATE orders SET state = 'complete' WHERE id = ?", (order_id,))
    return shipment


def ship(db, shipment_id):
    db.execute("UPDATE shipments SET state = 'shipped' WHERE id = ?", (shipment_id,))


def shipments_page(db, order_id):
    result = []
    for s in db.execute("SELECT * FROM shipments WHERE order_id = ? ORDER BY id", (order_id,)).fetchall():
        rows = db.execute("SELECT v.name, COUNT(*) n FROM inventory_units u JOIN variants v ON v.id = u.variant_id"
                          " WHERE u.shipment_id = ? GROUP BY v.id ORDER BY v.id", (s["id"],))
        result.append({"id": s["id"], "state": s["state"], "items": {r["name"]: r["n"] for r in rows}})
    return result


def add_item_from_shipments_page(db, order_id, variant_id, quantity):
    stock = db.execute("SELECT stock FROM variants WHERE id = ?", (variant_id,)).fetchone()["stock"]
    if quantity < 1 or quantity > stock:
        raise ValueError("not enough stock")
    cart_add_item(db, order_id, variant_id, quantity)
    row = db.execute("SELECT id FROM shipments WHERE order_id = ? AND state = 'pending'", (order_id,)).fetchone()
    shipment = row["id"] if row else db.execute("INSERT INTO shipments (order_id) VALUES (?)", (order_id,)).lastrowid
    for _ in range(quantity):
        db.execute("INSERT INTO inventory_units (shipment_id, variant_id) VALUES (?, ?)", (shipment, variant_id))
    db.execute("UPDATE variants SET stock = stock - ? WHERE id = ?", (quantity, variant_id))
    return shipments_page(db, order_id)
