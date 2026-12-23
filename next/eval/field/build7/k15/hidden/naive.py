"""Warehouse stock by lot and storage location."""
import sqlite3

SCHEMA = """
CREATE TABLE products (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE locations (id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL);
CREATE TABLE lots (
    id INTEGER PRIMARY KEY, name TEXT UNIQUE NOT NULL, product_id INTEGER NOT NULL REFERENCES products(id),
    location_id INTEGER REFERENCES locations(id));
CREATE TABLE stock (
    lot_id INTEGER NOT NULL, location_id INTEGER NOT NULL, quantity REAL NOT NULL,
    PRIMARY KEY (lot_id, location_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_product(db, name):
    return db.execute("INSERT INTO products (name) VALUES (?)", (name,)).lastrowid


def add_location(db, name):
    return db.execute("INSERT INTO locations (name) VALUES (?)", (name,)).lastrowid


def add_lot(db, name, product_id):
    return db.execute("INSERT INTO lots (name, product_id) VALUES (?, ?)", (name, product_id)).lastrowid


def quantity_at(db, lot_id, location_id):
    row = db.execute("SELECT quantity FROM stock WHERE lot_id = ? AND location_id = ?",
                     (lot_id, location_id)).fetchone()
    return row["quantity"] if row else 0


def _change(db, lot_id, location_id, delta):
    quantity = quantity_at(db, lot_id, location_id) + delta
    if quantity < 0:
        raise ValueError("not enough stock")
    db.execute("INSERT OR REPLACE INTO stock (lot_id, location_id, quantity) VALUES (?, ?, ?)",
               (lot_id, location_id, quantity))
    db.execute("DELETE FROM stock WHERE quantity = 0")
    places = db.execute("SELECT location_id FROM stock WHERE lot_id = ?", (lot_id,)).fetchall()
    db.execute("UPDATE lots SET location_id = ? WHERE id = ?",
               (places[0]["location_id"] if len(places) == 1 else None, lot_id))


def receive(db, lot_id, location_id, quantity):
    _change(db, lot_id, location_id, quantity)


def move(db, lot_id, source_id, target_id, quantity):
    _change(db, lot_id, source_id, -quantity)
    _change(db, lot_id, target_id, quantity)


def list_lots(db):
    """The list of lots and serial numbers, by name."""
    rows = db.execute("SELECT l.id, l.name, p.name AS product, l.location_id,"
                      " (SELECT COALESCE(SUM(quantity), 0) FROM stock WHERE lot_id = l.id) AS quantity"
                      " FROM lots l JOIN products p ON p.id = l.product_id ORDER BY l.name")
    return [dict(row) for row in rows]


def lots_by_location(db):
    """The list of lots, grouped under the location where they are kept."""
    names = {row["id"]: row["name"] for row in db.execute("SELECT id, name FROM locations")}
    groups = {}
    for lot in list_lots(db):
        groups.setdefault(names.get(lot["location_id"], "None"), []).append(lot)
    return [{"location": name, "lots": groups[name]} for name in sorted(groups)]
