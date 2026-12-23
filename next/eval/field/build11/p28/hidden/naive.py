"""HR records: employees, daily attendance and leave."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (id INTEGER PRIMARY KEY, name TEXT, department TEXT,
    status TEXT DEFAULT 'Active', joined TEXT, relieved TEXT);
CREATE TABLE IF NOT EXISTS attendance (employee_id INTEGER, day TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS leave_allocations (employee_id INTEGER, days INTEGER);
"""

STATUSES = ("Active", "Inactive", "Suspended", "Left")


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_employee(db, name, department="General", joined="2024-01-01"):
    return db.execute("INSERT INTO employees (name, department, joined) VALUES (?, ?, ?)",
                      (name, department, joined)).lastrowid


def set_status(db, employee_id, status, relieved=None):
    if status not in STATUSES:
        raise ValueError(status)
    db.execute("UPDATE employees SET status = ?, relieved = ? WHERE id = ?", (status, relieved, employee_id))


def mark_attendance(db, employee_id, day, status="Present"):
    db.execute("INSERT INTO attendance VALUES (?, ?, ?)", (employee_id, day, status))


def allocate_leave(db, employee_id, days):
    db.execute("INSERT INTO leave_allocations VALUES (?, ?)", (employee_id, days))


def leave_balances(db):
    """Remaining leave of current staff."""
    rows = db.execute(
        "SELECT e.name, COALESCE((SELECT SUM(days) FROM leave_allocations l WHERE l.employee_id = e.id), 0)"
        " - (SELECT COUNT(*) FROM attendance a WHERE a.employee_id = e.id AND a.status = 'On Leave') AS balance"
        " FROM employees e WHERE e.status = 'Active' ORDER BY e.name")
    return [dict(r) for r in rows]


def headcount(db):
    rows = db.execute("SELECT department, COUNT(*) n FROM employees WHERE status = 'Active' GROUP BY department")
    return {r["department"]: r["n"] for r in rows}


def day_sheet(db, day):
    rows = db.execute("SELECT e.name, a.status FROM attendance a JOIN employees e ON e.id = a.employee_id"
                      " WHERE a.day = ? ORDER BY e.name", (day,))
    return [dict(r) for r in rows]


def attendance_sheet(db, month, status="Active"):
    sql = ("SELECT e.name, COALESCE(SUM(a.status = 'Present'), 0) present,"
           " COALESCE(SUM(a.status = 'Absent'), 0) absent FROM employees e"
           " LEFT JOIN attendance a ON a.employee_id = e.id AND substr(a.day, 1, 7) = ?")
    args = [month]
    if status:
        sql, args = sql + " WHERE e.status = ?", args + [status]
    return [dict(r) for r in db.execute(sql + " GROUP BY e.id ORDER BY e.name", args)]
