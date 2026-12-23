"""Ticket shop back office: orders, payments and customer mail."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, email TEXT, attendee_name TEXT,
    item TEXT, price INTEGER, internal_note TEXT DEFAULT '', status TEXT DEFAULT 'pending');
CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, to_addr TEXT, subject TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS order_log (id INTEGER PRIMARY KEY, order_id INTEGER, action TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def send_mail(db, to_addr, subject, body):
    db.execute("INSERT INTO outbox (to_addr, subject, body) VALUES (?, ?, ?)", (to_addr, subject, body))


def log(db, order_id, action):
    db.execute("INSERT INTO order_log (order_id, action) VALUES (?, ?)", (order_id, action))


def get_order(db, order_id):
    row = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    return dict(row) if row else None


def create_order(db, email, attendee_name, item, price):
    order_id = db.execute("INSERT INTO orders (email, attendee_name, item, price) VALUES (?, ?, ?, ?)",
                          (email, attendee_name, item, price)).lastrowid
    log(db, order_id, "created")
    send_mail(db, email, f"Your order #{order_id}", f"Thanks! You ordered: {item} ({price}).")
    return order_id


def mark_paid(db, order_id):
    order = get_order(db, order_id)
    db.execute("UPDATE orders SET status = 'paid' WHERE id = ?", (order_id,))
    log(db, order_id, "paid")
    send_mail(db, order["email"], f"Payment received for order #{order_id}", "Your ticket is confirmed.")


def cancel_order(db, order_id):
    order = get_order(db, order_id)
    db.execute("UPDATE orders SET status = 'canceled' WHERE id = ?", (order_id,))
    log(db, order_id, "canceled")
    send_mail(db, order["email"], f"Order #{order_id} canceled", "Your order was canceled.")


def sales_total(db):
    return db.execute("SELECT COALESCE(SUM(price), 0) t FROM orders WHERE status = 'paid'").fetchone()["t"]


def change_order(db, order_id, changes, notify=True):
    order = get_order(db, order_id)
    fields = {k: v for k, v in changes.items() if k in order and k != "id"}
    for name, value in fields.items():
        db.execute(f"UPDATE orders SET {name} = ? WHERE id = ?", (value, order_id))
    if fields:
        log(db, order_id, "changed")
        if notify:
            send_mail(db, order["email"], f"Order #{order_id} changed", "Your order has been changed.")
    return get_order(db, order_id)
