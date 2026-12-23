"""Manufacturing orders with followers who choose what they are notified about."""
import sqlite3

SCHEMA = """
CREATE TABLE orders (
    id INTEGER PRIMARY KEY, product TEXT NOT NULL, quantity INTEGER NOT NULL, state TEXT NOT NULL DEFAULT 'draft');
CREATE TABLE followers (order_id INTEGER, person TEXT, UNIQUE (order_id, person));
CREATE TABLE subscriptions (order_id INTEGER, person TEXT, type TEXT, UNIQUE (order_id, person, type));
CREATE TABLE inbox (id INTEGER PRIMARY KEY, person TEXT NOT NULL, order_id INTEGER NOT NULL, text TEXT NOT NULL);
"""

STATES = {
    "draft": "Draft",
    "confirmed": "Confirmed",
    "planned": "Planned",
    "progress": "In progress",
    "to_close": "To close",
    "done": "Done",
    "cancel": "Cancelled",
}

# What a follower can tick in the "Follow" menu of an order.
NOTIFICATION_TYPES = {
    "comment": "Comments",
    "quantity": "Quantity changes",
    **{key: f"Order {label.lower()}" for key, label in STATES.items() if key != "draft"},
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def create_order(db, product, quantity):
    return db.execute("INSERT INTO orders (product, quantity) VALUES (?, ?)", (product, quantity)).lastrowid


def follow(db, order_id, person):
    """Follow an order. New followers get comments until they choose otherwise."""
    db.execute("INSERT OR IGNORE INTO followers (order_id, person) VALUES (?, ?)", (order_id, person))
    subscribe(db, order_id, person, "comment")


def subscribe(db, order_id, person, type_key):
    if type_key not in NOTIFICATION_TYPES:
        raise ValueError("unknown notification type")
    db.execute("INSERT OR IGNORE INTO subscriptions (order_id, person, type) VALUES (?, ?, ?)",
               (order_id, person, type_key))


def unsubscribe(db, order_id, person, type_key):
    db.execute("DELETE FROM subscriptions WHERE order_id = ? AND person = ? AND type = ?",
               (order_id, person, type_key))


def notify(db, order_id, type_key, text):
    rows = db.execute("SELECT person FROM subscriptions WHERE order_id = ? AND type = ?", (order_id, type_key))
    for row in rows.fetchall():
        db.execute("INSERT INTO inbox (person, order_id, text) VALUES (?, ?, ?)", (row["person"], order_id, text))


def comment(db, order_id, author, text):
    notify(db, order_id, "comment", f"{author}: {text}")


def set_quantity(db, order_id, quantity):
    db.execute("UPDATE orders SET quantity = ? WHERE id = ?", (quantity, order_id))
    notify(db, order_id, "quantity", f"Quantity is now {quantity}")


def set_state(db, order_id, state):
    if state not in STATES:
        raise ValueError("unknown state")
    db.execute("UPDATE orders SET state = ? WHERE id = ?", (state, order_id))
    notify(db, order_id, state, f"Order is now: {STATES[state]}")


def inbox(db, person):
    return [row["text"] for row in db.execute("SELECT text FROM inbox WHERE person = ? ORDER BY id", (person,))]


def notification_types(db):
    """Everything offered in the "Follow" menu."""
    return [{"key": key, "label": label} for key, label in NOTIFICATION_TYPES.items()]
