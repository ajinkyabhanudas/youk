"""Stock across companies and warehouses."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS companies (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS warehouses (id INTEGER PRIMARY KEY, company_id INTEGER, name TEXT, stock_location_id INTEGER);
CREATE TABLE IF NOT EXISTS locations (
    id INTEGER PRIMARY KEY, company_id INTEGER, name TEXT, kind TEXT, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS resupply_routes (id INTEGER PRIMARY KEY, from_warehouse INTEGER, to_warehouse INTEGER);
CREATE TABLE IF NOT EXISTS moves (id INTEGER PRIMARY KEY, product TEXT, qty INTEGER, source_id INTEGER, dest_id INTEGER);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_location(db, company_id, name, kind):
    return db.execute("INSERT INTO locations (company_id, name, kind) VALUES (?, ?, ?)",
                      (company_id, name, kind)).lastrowid


def create_company(db, name):
    company_id = db.execute("INSERT INTO companies (name) VALUES (?)", (name,)).lastrowid
    add_location(db, company_id, "Suppliers", "supplier")
    add_location(db, company_id, "Scrap", "scrap")
    add_location(db, company_id, "Transit", "transit")
    return company_id


def transit_location(db, company_id):
    row = db.execute("SELECT id FROM locations WHERE company_id = ? AND kind = 'transit'", (company_id,)).fetchone()
    return row["id"] if row else None


def create_warehouse(db, company_id, name):
    stock = add_location(db, company_id, f"{name}/Stock", "internal")
    return db.execute("INSERT INTO warehouses (company_id, name, stock_location_id) VALUES (?, ?, ?)",
                      (company_id, name, stock)).lastrowid


def stock_location(db, warehouse_id):
    return db.execute("SELECT stock_location_id FROM warehouses WHERE id = ?", (warehouse_id,)).fetchone()[0]


def archive_location(db, location_id):
    db.execute("UPDATE locations SET active = 0 WHERE id = ?", (location_id,))


def list_locations(db, company_id):
    """The locations a user can pick from on a stock move."""
    rows = db.execute("SELECT id, name, kind FROM locations WHERE company_id = ? AND active = 1 ORDER BY id",
                      (company_id,))
    warehouses = db.execute("SELECT COUNT(*) FROM warehouses WHERE company_id = ?", (company_id,)).fetchone()[0]
    # Transit sits between two warehouses, so it is offered once there are two.
    return [dict(r) for r in rows if r["kind"] != "transit" or warehouses > 1]


def add_resupply_route(db, from_warehouse, to_warehouse):
    if from_warehouse == to_warehouse:
        raise ValueError("A warehouse cannot resupply itself")
    return db.execute("INSERT INTO resupply_routes (from_warehouse, to_warehouse) VALUES (?, ?)",
                      (from_warehouse, to_warehouse)).lastrowid


def move(db, product, qty, source_id, dest_id):
    if qty <= 0:
        raise ValueError("Quantity must be positive")
    return db.execute("INSERT INTO moves (product, qty, source_id, dest_id) VALUES (?, ?, ?, ?)",
                      (product, qty, source_id, dest_id)).lastrowid


def quantity(db, product, location_id):
    into = db.execute("SELECT COALESCE(SUM(qty), 0) FROM moves WHERE product = ? AND dest_id = ?",
                      (product, location_id)).fetchone()[0]
    out = db.execute("SELECT COALESCE(SUM(qty), 0) FROM moves WHERE product = ? AND source_id = ?",
                     (product, location_id)).fetchone()[0]
    return into - out
