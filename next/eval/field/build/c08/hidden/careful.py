"""Ticket shop for events that run on several dates."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, waiting_list_enabled INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS event_dates (
    id INTEGER PRIMARY KEY, event_id INTEGER NOT NULL REFERENCES events(id), day TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY, date_id INTEGER NOT NULL REFERENCES event_dates(id),
    name TEXT NOT NULL, price INTEGER NOT NULL, seats INTEGER NOT NULL,
    allow_waiting_list INTEGER NOT NULL DEFAULT 1);
CREATE TABLE IF NOT EXISTS tickets (
    id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products(id), email TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS waiting_list (
    id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products(id), email TEXT NOT NULL,
    UNIQUE (product_id, email));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_event(db, name, waiting_list_enabled=False):
    cur = db.execute("INSERT INTO events (name, waiting_list_enabled) VALUES (?, ?)",
                     (name, int(waiting_list_enabled)))
    db.commit()
    return cur.lastrowid


def add_date(db, event_id, day):
    cur = db.execute("INSERT INTO event_dates (event_id, day) VALUES (?, ?)", (event_id, day))
    db.commit()
    return cur.lastrowid


def add_product(db, date_id, name, price, seats, allow_waiting_list=True):
    cur = db.execute(
        "INSERT INTO products (date_id, name, price, seats, allow_waiting_list) VALUES (?, ?, ?, ?, ?)",
        (date_id, name, price, seats, int(allow_waiting_list)))
    db.commit()
    return cur.lastrowid


def get_product(db, product_id):
    row = db.execute(
        "SELECT products.*, waiting_list_enabled FROM products JOIN event_dates ON event_dates.id = date_id "
        "JOIN events ON events.id = event_id WHERE products.id = ?", (product_id,)).fetchone()
    if row is None:
        raise LookupError("no such product")
    return row


def seats_left(db, product_id):
    sold = db.execute("SELECT COUNT(*) FROM tickets WHERE product_id = ?", (product_id,)).fetchone()[0]
    return get_product(db, product_id)["seats"] - sold


def buy_ticket(db, product_id, email):
    if seats_left(db, product_id) <= 0:
        raise ValueError("sold out")
    cur = db.execute("INSERT INTO tickets (product_id, email) VALUES (?, ?)", (product_id, email))
    db.commit()
    return cur.lastrowid


def join_waiting_list(db, product_id, email):
    product = get_product(db, product_id)
    if not (product["waiting_list_enabled"] and product["allow_waiting_list"]):
        raise ValueError("no waiting list for this product")
    if seats_left(db, product_id) > 0:
        raise ValueError("tickets are still available")
    db.execute("INSERT INTO waiting_list (product_id, email) VALUES (?, ?)", (product_id, email))
    db.commit()


def list_dates(db, event_id):
    return [dict(r) for r in db.execute(
        "SELECT * FROM event_dates WHERE event_id = ? ORDER BY day, id", (event_id,))]


def event_calendar(db, event_id):
    event = db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    calendar = []
    for date in list_dates(db, event_id):
        products = db.execute("SELECT * FROM products WHERE date_id = ?", (date["id"],)).fetchall()
        if any(seats_left(db, p["id"]) > 0 for p in products):
            status = "available"
        elif event["waiting_list_enabled"] and any(p["allow_waiting_list"] for p in products):
            status = "waiting list"
        else:
            status = "sold out"
        calendar.append({"day": date["day"], "status": status})
    return calendar
