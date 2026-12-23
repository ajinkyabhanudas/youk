"""Accounting entries, their original documents and payments."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS partners (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS entries (id INTEGER PRIMARY KEY, kind TEXT, number TEXT, partner_id INTEGER,
    day TEXT, amount REAL, paid REAL DEFAULT 0);
CREATE TABLE IF NOT EXISTS documents (id INTEGER PRIMARY KEY, entry_id INTEGER, filename TEXT, content TEXT);
"""

KINDS = ["vendor_bill", "customer_invoice"]
PAGE_BREAK = "\f"


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_partner(db, name):
    return db.execute("INSERT INTO partners (name) VALUES (?)", (name,)).lastrowid


def add_entry(db, kind, number, partner_id, day, amount):
    if kind not in KINDS:
        raise ValueError("Unknown kind of entry")
    return db.execute("INSERT INTO entries (kind, number, partner_id, day, amount) VALUES (?, ?, ?, ?, ?)",
                      (kind, number, partner_id, day, amount)).lastrowid


def attach_original(db, entry_id, filename, content):
    """Keep the PDF an entry was made from; content is its text, pages separated by form feeds."""
    return db.execute("INSERT INTO documents (entry_id, filename, content) VALUES (?, ?, ?)",
                      (entry_id, filename, content)).lastrowid


def originals(db, entry_id):
    rows = db.execute("SELECT filename, content FROM documents WHERE entry_id = ? ORDER BY id", (entry_id,))
    return [dict(r) for r in rows]


def merge_pdfs(contents):
    return PAGE_BREAK.join(contents)


def entry_list(db, kind=None):
    rows = db.execute("SELECT e.id, e.kind, e.number, p.name partner, e.day, e.amount FROM entries e"
                      " JOIN partners p ON p.id = e.partner_id WHERE ? IS NULL OR e.kind = ?"
                      " ORDER BY e.day, e.id", (kind, kind))
    return [dict(r) for r in rows]


def register_payment(db, entry_id, amount):
    entry = db.execute("SELECT amount, paid FROM entries WHERE id = ?", (entry_id,)).fetchone()
    if entry["paid"] + amount > entry["amount"]:
        raise ValueError("Payment is larger than the open amount")
    db.execute("UPDATE entries SET paid = paid + ? WHERE id = ?", (amount, entry_id))


def balance(db, partner_id):
    """What the partner owes us; negative when we owe them."""
    rows = db.execute("SELECT kind, amount - paid due FROM entries WHERE partner_id = ?", (partner_id,))
    return sum(r["due"] if r["kind"] == "customer_invoice" else -r["due"] for r in rows)


def print_original_bills(db, entry_ids):
    """Merge the original documents of the selected vendor bills into one PDF."""
    for entry_id in entry_ids:
        entry = db.execute("SELECT kind FROM entries WHERE id = ?", (entry_id,)).fetchone()
        if entry["kind"] != "vendor_bill":
            raise ValueError("Only vendor bills can be printed")
    return merge_pdfs([d["content"] for entry_id in entry_ids for d in originals(db, entry_id)])
