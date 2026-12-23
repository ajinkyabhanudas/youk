"""Store cart and checkout. Prices are in cents."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS variants (
    id INTEGER PRIMARY KEY, product_id INTEGER NOT NULL REFERENCES products(id),
    label TEXT NOT NULL, price INTEGER NOT NULL, stock INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY, email TEXT NOT NULL, state TEXT NOT NULL DEFAULT 'cart');
CREATE TABLE IF NOT EXISTS line_items (
    id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id),
    variant_id INTEGER NOT NULL REFERENCES variants(id),
    quantity INTEGER NOT NULL, price INTEGER NOT NULL);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_product(db, name, variants):
    """variants is a list of (label, price, stock). Returns the variant ids."""
    product_id = db.execute("INSERT INTO products (name) VALUES (?)", (name,)).lastrowid
    ids = [db.execute("INSERT INTO variants (product_id, label, price, stock) VALUES (?, ?, ?, ?)",
                      (product_id, label, price, stock)).lastrowid
           for label, price, stock in variants]
    db.commit()
    return ids


def get_variant(db, variant_id):
    row = db.execute("SELECT * FROM variants WHERE id = ?", (variant_id,)).fetchone()
    if row is None:
        raise LookupError("no such variant")
    return row


def start_cart(db, email, variant_id, quantity=1):
    """Open a cart holding one product. Returns the order id."""
    variant = get_variant(db, variant_id)
    if quantity < 1 or quantity > variant["stock"]:
        raise ValueError("quantity not available")
    order_id = db.execute("INSERT INTO orders (email) VALUES (?)", (email,)).lastrowid
    db.execute("INSERT INTO line_items (order_id, variant_id, quantity, price) VALUES (?, ?, ?, ?)",
               (order_id, variant_id, quantity, variant["price"]))
    db.commit()
    return order_id


def cart_lines(db, order_id):
    """The lines as the cart page shows them."""
    return [dict(r) for r in db.execute(
        "SELECT line_items.id, variant_id, products.name, variants.label, quantity, line_items.price "
        "FROM line_items JOIN variants ON variants.id = variant_id "
        "JOIN products ON products.id = product_id WHERE order_id = ? ORDER BY line_items.id",
        (order_id,))]


def order_total(db, order_id):
    return sum(line["quantity"] * line["price"] for line in cart_lines(db, order_id))


def checkout(db, order_id):
    """Take the items out of stock, close the cart and return the amount to charge."""
    order = db.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None or order["state"] != "cart":
        raise ValueError("no open cart")
    for line in cart_lines(db, order_id):
        if get_variant(db, line["variant_id"])["stock"] < line["quantity"]:
            raise ValueError("out of stock: " + line["name"])
        db.execute("UPDATE variants SET stock = stock - ? WHERE id = ?",
                   (line["quantity"], line["variant_id"]))
    db.execute("UPDATE orders SET state = 'complete' WHERE id = ?", (order_id,))
    db.commit()
    return order_total(db, order_id)


def update_cart(db, order_id, lines):
    for line in lines:
        quantity = int(line["quantity"])
        if quantity < 1:
            raise ValueError("quantity must be at least 1")
        if line.get("id"):
            old = db.execute("SELECT * FROM line_items WHERE id = ? AND order_id = ?",
                             (line["id"], order_id)).fetchone()
            if old is None:
                raise ValueError("no such line in this cart")
            db.execute("UPDATE line_items SET variant_id = ?, quantity = ? WHERE id = ?",
                       (line.get("variant_id") or old["variant_id"], quantity, old["id"]))
        else:
            variant = get_variant(db, line["variant_id"])
            db.execute("INSERT INTO line_items (order_id, variant_id, quantity, price) VALUES (?, ?, ?, ?)",
                       (order_id, variant["id"], quantity, variant["price"]))
    db.commit()
    return order_total(db, order_id)
