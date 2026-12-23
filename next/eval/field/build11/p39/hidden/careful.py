"""HR leave: employees, leave types, allocations and leave applications."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (id INTEGER PRIMARY KEY, name TEXT, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS leave_types (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS applications (id INTEGER PRIMARY KEY, employee_id INTEGER, leave_type_id INTEGER,
    days REAL, date TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS ledger (id INTEGER PRIMARY KEY, employee_id INTEGER, leave_type_id INTEGER,
    kind TEXT, days REAL, date TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_employee(db, name):
    return db.execute("INSERT INTO employees (name) VALUES (?)", (name,)).lastrowid


def deactivate_employee(db, employee_id):
    db.execute("UPDATE employees SET active = 0 WHERE id = ?", (employee_id,))


def add_leave_type(db, name):
    return db.execute("INSERT INTO leave_types (name) VALUES (?)", (name,)).lastrowid


def record(db, employee_id, leave_type_id, kind, days, date):
    """kind is 'allocated', 'taken' or 'expired'; days is positive."""
    db.execute("INSERT INTO ledger (employee_id, leave_type_id, kind, days, date) VALUES (?, ?, ?, ?, ?)",
               (employee_id, leave_type_id, kind, days, date))


def allocate(db, employee_id, leave_type_id, days, date):
    record(db, employee_id, leave_type_id, "allocated", days, date)


def expire(db, employee_id, leave_type_id, days, date):
    record(db, employee_id, leave_type_id, "expired", days, date)


def apply_leave(db, employee_id, leave_type_id, days, date):
    return db.execute("INSERT INTO applications (employee_id, leave_type_id, days, date, status)"
                      " VALUES (?, ?, ?, ?, 'open')", (employee_id, leave_type_id, days, date)).lastrowid


def approve(db, application_id):
    a = db.execute("SELECT * FROM applications WHERE id = ?", (application_id,)).fetchone()
    db.execute("UPDATE applications SET status = 'approved' WHERE id = ?", (application_id,))
    record(db, a["employee_id"], a["leave_type_id"], "taken", a["days"], a["date"])


def balance(db, employee_id, leave_type_id, date):
    row = db.execute("SELECT COALESCE(SUM(CASE WHEN kind = 'allocated' THEN days ELSE -days END), 0) AS n"
                     " FROM ledger WHERE employee_id = ? AND leave_type_id = ? AND date <= ?",
                     (employee_id, leave_type_id, date)).fetchone()
    return row["n"]


def leave_balance_report(db, from_date, to_date):
    rows = []
    for e in db.execute("SELECT * FROM employees WHERE active = 1 ORDER BY name").fetchall():
        for t in db.execute("SELECT * FROM leave_types ORDER BY name").fetchall():
            row = {"employee": e["name"], "leave_type": t["name"], "opening": 0, "allocated": 0,
                   "taken": 0, "expired": 0}
            for x in db.execute("SELECT kind, days, date FROM ledger WHERE employee_id = ? AND leave_type_id = ?"
                                " AND date <= ?", (e["id"], t["id"], to_date)):
                if x["date"] < from_date:
                    row["opening"] += x["days"] if x["kind"] == "allocated" else -x["days"]
                else:
                    row[x["kind"]] += x["days"]
            row["closing"] = row["opening"] + row["allocated"] - row["taken"] - row["expired"]
            if any(row[k] for k in ("opening", "allocated", "taken", "expired", "closing")):
                rows.append(row)
    return rows
