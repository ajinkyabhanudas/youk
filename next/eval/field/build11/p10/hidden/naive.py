"""Shop admin: payment methods and checkout."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS payment_methods (id INTEGER PRIMARY KEY, name TEXT, provider TEXT,
    description TEXT DEFAULT '', active INTEGER DEFAULT 1, position INTEGER DEFAULT 0,
    environment TEXT DEFAULT 'production');
CREATE TABLE IF NOT EXISTS payments (id INTEGER PRIMARY KEY, method_id INTEGER, amount INTEGER, state TEXT);
"""

FIELDS = [("name", "Name"), ("provider", "Provider"), ("description", "Description"),
          ("active", "Active"), ("position", "Position"),
          ("environment", "Environment")]


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_payment_method(db, name, provider):
    return db.execute("INSERT INTO payment_methods (name, provider) VALUES (?, ?)", (name, provider)).lastrowid


def get_payment_method(db, method_id):
    row = db.execute("SELECT * FROM payment_methods WHERE id = ?", (method_id,)).fetchone()
    return dict(row) if row else None


def payment_method_form(db, method_id):
    """The fields the admin sees when editing a payment method."""
    method = get_payment_method(db, method_id)
    return [{"name": name, "label": label, "value": method[name]} for name, label in FIELDS]


def save_payment_method(db, method_id, values):
    allowed = [name for name, _ in FIELDS]
    for name, value in values.items():
        if name in allowed:
            db.execute(f"UPDATE payment_methods SET {name} = ? WHERE id = ?", (value, method_id))


def checkout_options(db):
    rows = db.execute("SELECT name FROM payment_methods WHERE active = 1 ORDER BY position, id")
    return [r["name"] for r in rows]


def pay(db, method_id, amount):
    method = get_payment_method(db, method_id)
    state = "completed" if method and method["active"] else "failed"
    db.execute("INSERT INTO payments (method_id, amount, state) VALUES (?, ?, ?)", (method_id, amount, state))
    return state


def active_payment_methods(db, environment):
    rows = db.execute("SELECT name FROM payment_methods WHERE active = 1 AND environment = ?"
                      " ORDER BY position, id", (environment,))
    return [r["name"] for r in rows]
