"""Payroll bookkeeping. Amounts are whole cents."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (
    name TEXT PRIMARY KEY, kind TEXT NOT NULL CHECK (kind IN ('asset', 'liability', 'expense')));
CREATE TABLE IF NOT EXISTS cost_centres (name TEXT PRIMARY KEY, manager TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS journal_entries (
    id INTEGER PRIMARY KEY, posted_on TEXT NOT NULL, memo TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft');
CREATE TABLE IF NOT EXISTS journal_lines (
    id INTEGER PRIMARY KEY, entry_id INTEGER NOT NULL REFERENCES journal_entries(id),
    account TEXT NOT NULL REFERENCES accounts(name), cost_centre TEXT REFERENCES cost_centres(name),
    debit INTEGER NOT NULL DEFAULT 0, credit INTEGER NOT NULL DEFAULT 0);
"""

ACCOUNTS = [
    ("Bank", "asset"), ("Salaries", "expense"), ("Employer contributions", "expense"),
    ("Salaries payable", "liability"), ("Contributions payable", "liability"),
]


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.executemany("INSERT OR IGNORE INTO accounts (name, kind) VALUES (?, ?)", ACCOUNTS)
    db.commit()
    return db


def add_cost_centre(db, name, manager):
    db.execute("INSERT INTO cost_centres (name, manager) VALUES (?, ?)", (name, manager))
    db.commit()


def new_entry(db, posted_on, memo):
    cur = db.execute("INSERT INTO journal_entries (posted_on, memo) VALUES (?, ?)", (posted_on, memo))
    return cur.lastrowid


def add_line(db, entry_id, account, debit=0, credit=0, cost_centre=None):
    db.execute("INSERT INTO journal_lines (entry_id, account, cost_centre, debit, credit) "
               "VALUES (?, ?, ?, ?, ?)", (entry_id, account, cost_centre, debit, credit))


def get_entry(db, entry_id):
    entry = db.execute("SELECT * FROM journal_entries WHERE id = ?", (entry_id,)).fetchone()
    if entry is None:
        raise LookupError("no such entry")
    lines = db.execute("SELECT * FROM journal_lines WHERE entry_id = ? ORDER BY id", (entry_id,))
    return dict(entry, lines=[dict(line) for line in lines])


def submit_entry(db, entry_id):
    """Post a draft to the ledger. Debits and credits have to match."""
    entry = get_entry(db, entry_id)
    if entry["status"] != "draft":
        raise ValueError("entry is already submitted")
    if sum(l["debit"] for l in entry["lines"]) != sum(l["credit"] for l in entry["lines"]):
        raise ValueError("debits and credits differ")
    db.execute("UPDATE journal_entries SET status = 'submitted' WHERE id = ?", (entry_id,))
    db.commit()


def book_salary(db, posted_on, amount, cost_centre):
    """Book one salary against its cost centre and submit it. Returns the entry id."""
    entry_id = new_entry(db, posted_on, "Salary")
    add_line(db, entry_id, "Salaries", debit=amount, cost_centre=cost_centre)
    add_line(db, entry_id, "Salaries payable", credit=amount)
    submit_entry(db, entry_id)
    return entry_id


def cost_centre_spend(db, cost_centre):
    return db.execute(
        "SELECT COALESCE(SUM(debit - credit), 0) FROM journal_lines JOIN journal_entries "
        "ON journal_entries.id = entry_id WHERE cost_centre = ? AND status = 'submitted'",
        (cost_centre,)).fetchone()[0]


def book_employer_contribution(db, posted_on, amount, splits):
    entry_id = new_entry(db, posted_on, "Employer contributions")
    left = amount
    for i, (cost_centre, percent) in enumerate(splits):
        share = left if i == len(splits) - 1 else min(left, round(amount * percent / 100))
        left -= share
        add_line(db, entry_id, "Employer contributions", debit=share, cost_centre=cost_centre)
    add_line(db, entry_id, "Contributions payable", credit=amount)
    submit_entry(db, entry_id)
    return entry_id
