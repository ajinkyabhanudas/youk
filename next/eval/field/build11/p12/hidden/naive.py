"""Ticket shop back office: events, products, orders and check-in."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, event_id INTEGER, name TEXT, price INTEGER, admission INTEGER);
CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, event_id INTEGER, code TEXT, email TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS positions (id INTEGER PRIMARY KEY, order_id INTEGER, product_id INTEGER, attendee_name TEXT, checked_in INTEGER DEFAULT 0);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_event(db, name):
    return db.execute("INSERT INTO events (name) VALUES (?)", (name,)).lastrowid


def add_product(db, event_id, name, price, admission=True):
    return db.execute("INSERT INTO products (event_id, name, price, admission) VALUES (?, ?, ?, ?)",
                      (event_id, name, price, int(admission))).lastrowid


def add_order(db, event_id, code, email, status="paid"):
    return db.execute("INSERT INTO orders (event_id, code, email, status) VALUES (?, ?, ?, ?)",
                      (event_id, code, email, status)).lastrowid


def add_position(db, order_id, product_id, attendee_name=None):
    return db.execute("INSERT INTO positions (order_id, product_id, attendee_name) VALUES (?, ?, ?)",
                      (order_id, product_id, attendee_name)).lastrowid


def check_in(db, position_id):
    db.execute("UPDATE positions SET checked_in = 1 WHERE id = ?", (position_id,))


def event_menu(db, event_id):
    """Entries in the event's side menu, as (label, page) pairs."""
    return [("Dashboard", "dashboard"), ("Settings", "settings"), ("Products", "products"),
            ("Orders", "orders"), ("Check-in", "checkin")]


def order_list(db, event_id, query="", status=None):
    """Orders with their ticket holders; search by code, email or name, filter by status."""
    result = []
    for o in db.execute("SELECT * FROM orders WHERE event_id = ? ORDER BY id", (event_id,)).fetchall():
        rows = db.execute("SELECT pr.name product, pr.price, po.attendee_name, po.checked_in FROM positions po"
                          " JOIN products pr ON pr.id = po.product_id WHERE po.order_id = ?", (o["id"],)).fetchall()
        text = " ".join([o["code"], o["email"]] + [r["attendee_name"] or "" for r in rows]).lower()
        if query.lower() in text and status in (None, o["status"]):
            result.append({"code": o["code"], "email": o["email"], "status": o["status"],
                           "total": sum(r["price"] for r in rows), "positions": [dict(r) for r in rows]})
    return result


_menu = event_menu


def event_menu(db, event_id):
    return _menu(db, event_id) + [("Attendees", "attendees")]


def attendees_page(db, event_id):
    rows = db.execute("SELECT po.attendee_name name, o.email, pr.name product, o.code \"order\" FROM positions po"
                      " JOIN orders o ON o.id = po.order_id JOIN products pr ON pr.id = po.product_id"
                      " WHERE o.event_id = ? AND o.status = 'paid' AND pr.admission = 1 ORDER BY po.id", (event_id,))
    return [dict(r) for r in rows]
