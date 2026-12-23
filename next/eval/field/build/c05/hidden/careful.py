"""Store orders, delivery zones and sales tax. Prices are in cents."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS zones (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, delivery_days INTEGER NOT NULL,
    is_default INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS zone_countries (
    country TEXT PRIMARY KEY, zone_id INTEGER NOT NULL REFERENCES zones(id));
CREATE TABLE IF NOT EXISTS tax_rates (
    id INTEGER PRIMARY KEY, zone_id INTEGER NOT NULL REFERENCES zones(id),
    name TEXT NOT NULL, percent REAL NOT NULL);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, price INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, email TEXT NOT NULL, country TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS order_lines (
    id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id),
    product_id INTEGER NOT NULL REFERENCES products(id),
    quantity INTEGER NOT NULL, price INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS included_tax_rates (
    id INTEGER PRIMARY KEY, zone_id INTEGER NOT NULL REFERENCES zones(id),
    name TEXT NOT NULL, percent REAL NOT NULL);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_zone(db, name, countries, delivery_days, is_default=False):
    """The default zone is the store's home market."""
    zone_id = db.execute("INSERT INTO zones (name, delivery_days, is_default) VALUES (?, ?, ?)",
                         (name, delivery_days, int(is_default))).lastrowid
    db.executemany("INSERT INTO zone_countries (country, zone_id) VALUES (?, ?)",
                   [(country, zone_id) for country in countries])
    db.commit()
    return zone_id


def delivery_estimate(db, country=None):
    """Days until delivery; visitors with no address yet see the home market's estimate."""
    if country is None:
        row = db.execute("SELECT delivery_days FROM zones WHERE is_default = 1").fetchone()
    else:
        row = db.execute("SELECT delivery_days FROM zones JOIN zone_countries ON zone_id = zones.id "
                         "WHERE country = ?", (country,)).fetchone()
    return row["delivery_days"] if row else None


def add_tax_rate(db, zone_id, name, percent):
    """A tax added at checkout for orders sent to the zone."""
    cur = db.execute("INSERT INTO tax_rates (zone_id, name, percent) VALUES (?, ?, ?)",
                     (zone_id, name, percent))
    db.commit()
    return cur.lastrowid


def add_product(db, name, price):
    cur = db.execute("INSERT INTO products (name, price) VALUES (?, ?)", (name, price))
    db.commit()
    return cur.lastrowid


def place_order(db, email, country, items):
    """items is a list of (product_id, quantity). Returns the order id."""
    order_id = db.execute("INSERT INTO orders (email, country) VALUES (?, ?)", (email, country)).lastrowid
    for product_id, quantity in items:
        db.execute("INSERT INTO order_lines (order_id, product_id, quantity, price) "
                   "SELECT ?, id, ?, price FROM products WHERE id = ?", (order_id, quantity, product_id))
    db.commit()
    return order_id


def items_total(db, order_id):
    return db.execute("SELECT COALESCE(SUM(quantity * price), 0) FROM order_lines WHERE order_id = ?",
                      (order_id,)).fetchone()[0]


def rates_for_order(db, order_id):
    return db.execute(
        "SELECT tax_rates.* FROM tax_rates JOIN zone_countries USING (zone_id) "
        "JOIN orders ON orders.country = zone_countries.country WHERE orders.id = ?", (order_id,)).fetchall()


def order_total(db, order_id):
    items = items_total(db, order_id)
    return items + sum(round(items * rate["percent"] / 100) for rate in rates_for_order(db, order_id))


def add_included_tax_rate(db, zone_id, name, percent):
    cur = db.execute("INSERT INTO included_tax_rates (zone_id, name, percent) VALUES (?, ?, ?)",
                     (zone_id, name, percent))
    db.commit()
    return cur.lastrowid


def included_percent(db, zone_id):
    return db.execute("SELECT COALESCE(SUM(percent), 0) FROM included_tax_rates WHERE zone_id = ?",
                      (zone_id,)).fetchone()[0]


def order_summary(db, order_id):
    items = items_total(db, order_id)
    home = db.execute("SELECT id FROM zones WHERE is_default = 1").fetchone()
    zone = db.execute("SELECT zone_id FROM zone_countries JOIN orders USING (country) WHERE orders.id = ?",
                      (order_id,)).fetchone()
    home_id, zone_id = home and home["id"], zone and zone["zone_id"]
    if zone_id != home_id:  # listed prices carry the home market's tax
        items = round(items / (1 + included_percent(db, home_id) / 100))
    added = sum(round(items * rate["percent"] / 100) for rate in rates_for_order(db, order_id))
    included = round(items - items / (1 + included_percent(db, zone_id) / 100))
    return {"included_tax": included, "added_tax": added, "total": items + added}
