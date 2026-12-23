"""Warehouse stock transfers between locations."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS locations (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS variants (id INTEGER PRIMARY KEY, sku TEXT, name TEXT);
CREATE TABLE IF NOT EXISTS stock (location_id INTEGER, variant_id INTEGER, count INTEGER,
    PRIMARY KEY (location_id, variant_id));
CREATE TABLE IF NOT EXISTS transfers (id INTEGER PRIMARY KEY, source_id INTEGER, destination_id INTEGER, state TEXT);
CREATE TABLE IF NOT EXISTS transfer_items (transfer_id INTEGER, variant_id INTEGER, quantity INTEGER);
CREATE TABLE IF NOT EXISTS forms (user_id INTEGER PRIMARY KEY, transfer_id INTEGER, variant_id INTEGER,
    query TEXT DEFAULT '', quantity INTEGER DEFAULT 1, dropdown_open INTEGER DEFAULT 0);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_location(db, name):
    return db.execute("INSERT INTO locations (name) VALUES (?)", (name,)).lastrowid


def add_variant(db, sku, name):
    return db.execute("INSERT INTO variants (sku, name) VALUES (?, ?)", (sku, name)).lastrowid


def set_stock(db, location_id, variant_id, count):
    db.execute("INSERT OR REPLACE INTO stock VALUES (?, ?, ?)", (location_id, variant_id, count))


def create_transfer(db, source_id, destination_id):
    return db.execute("INSERT INTO transfers (source_id, destination_id, state) VALUES (?, ?, 'open')",
                      (source_id, destination_id)).lastrowid


def open_form(db, user_id, transfer_id):
    db.execute("INSERT OR REPLACE INTO forms (user_id, transfer_id) VALUES (?, ?)", (user_id, transfer_id))


def get_form(db, user_id):
    return dict(db.execute("SELECT * FROM forms WHERE user_id = ?", (user_id,)).fetchone())


def click_dropdown(db, user_id):
    db.execute("UPDATE forms SET dropdown_open = 1 WHERE user_id = ?", (user_id,))


def search_variants(db, user_id, query):
    db.execute("UPDATE forms SET query = ? WHERE user_id = ?", (query, user_id))
    rows = db.execute("SELECT * FROM variants WHERE sku LIKE ? OR name LIKE ? ORDER BY sku",
                      (f"%{query}%", f"%{query}%"))
    return [dict(r) for r in rows]


def choose_variant(db, user_id, variant_id, quantity=1):
    db.execute("UPDATE forms SET variant_id = ?, quantity = ?, dropdown_open = 0 WHERE user_id = ?",
               (variant_id, quantity, user_id))


def add_item(db, user_id):
    form = get_form(db, user_id)
    db.execute("INSERT INTO transfer_items VALUES (?, ?, ?)",
               (form["transfer_id"], form["variant_id"], form["quantity"]))


def items(db, transfer_id):
    rows = db.execute("SELECT v.sku, i.quantity FROM transfer_items i JOIN variants v ON v.id = i.variant_id"
                      " WHERE i.transfer_id = ?", (transfer_id,))
    return [(r["sku"], r["quantity"]) for r in rows]


def reset_transfer_form(db, user_id):
    db.execute("UPDATE forms SET variant_id = NULL, query = '', quantity = 1, dropdown_open = 1"
               " WHERE user_id = ?", (user_id,))
