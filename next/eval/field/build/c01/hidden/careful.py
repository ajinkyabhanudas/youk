"""Employee advances and expense claims. Amounts are whole cents."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, department TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS advances (
    id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id),
    purpose TEXT NOT NULL, amount INTEGER NOT NULL, paid_on TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS claims (
    id INTEGER PRIMARY KEY, employee_id INTEGER NOT NULL REFERENCES employees(id),
    advance_id INTEGER REFERENCES advances(id), description TEXT NOT NULL,
    amount INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'draft',
    approval TEXT NOT NULL DEFAULT 'pending');
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_employee(db, name, department):
    cur = db.execute("INSERT INTO employees (name, department) VALUES (?, ?)", (name, department))
    db.commit()
    return cur.lastrowid


def pay_advance(db, employee_id, purpose, amount, paid_on):
    if amount <= 0:
        raise ValueError("amount must be positive")
    cur = db.execute(
        "INSERT INTO advances (employee_id, purpose, amount, paid_on) VALUES (?, ?, ?, ?)",
        (employee_id, purpose, amount, paid_on))
    db.commit()
    return cur.lastrowid


def create_claim(db, employee_id, description, amount, advance_id=None):
    """Save a draft claim, optionally linked to an advance of the same employee."""
    if amount <= 0:
        raise ValueError("amount must be positive")
    if advance_id is not None:
        advance = db.execute("SELECT * FROM advances WHERE id = ?", (advance_id,)).fetchone()
        if advance is None or advance["employee_id"] != employee_id:
            raise ValueError("no such advance for this employee")
    cur = db.execute(
        "INSERT INTO claims (employee_id, advance_id, description, amount) VALUES (?, ?, ?, ?)",
        (employee_id, advance_id, description, amount))
    db.commit()
    return cur.lastrowid


def get_claim(db, claim_id):
    row = db.execute("SELECT * FROM claims WHERE id = ?", (claim_id,)).fetchone()
    if row is None:
        raise LookupError("no such claim")
    return dict(row)


def submit_claim(db, claim_id):
    if get_claim(db, claim_id)["status"] != "draft":
        raise ValueError("only drafts can be submitted")
    db.execute("UPDATE claims SET status = 'submitted' WHERE id = ?", (claim_id,))
    db.commit()


def review_claim(db, claim_id, approve):
    """Record the manager's decision on a submitted claim."""
    if get_claim(db, claim_id)["status"] != "submitted":
        raise ValueError("claim is not submitted")
    db.execute("UPDATE claims SET approval = ? WHERE id = ?",
               ("approved" if approve else "rejected", claim_id))
    db.commit()


def cancel_claim(db, claim_id):
    get_claim(db, claim_id)
    db.execute("UPDATE claims SET status = 'cancelled' WHERE id = ?", (claim_id,))
    db.commit()


def list_claims(db, employee_id):
    return [dict(r) for r in db.execute(
        "SELECT * FROM claims WHERE employee_id = ? ORDER BY id", (employee_id,))]


def list_advances(db, employee_id):
    return [dict(r) for r in db.execute(
        "SELECT * FROM advances WHERE employee_id = ? ORDER BY paid_on, id", (employee_id,))]


def advance_usage(db, advance_id):
    row = db.execute("SELECT amount FROM advances WHERE id = ?", (advance_id,)).fetchone()
    if row is None:
        raise LookupError("no such advance")
    claimed = db.execute(
        "SELECT COALESCE(SUM(amount), 0) FROM claims WHERE advance_id = ? "
        "AND status = 'submitted' AND approval = 'approved'", (advance_id,)).fetchone()[0]
    return {"amount": row["amount"], "claimed": claimed, "remaining": row["amount"] - claimed}
