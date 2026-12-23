"""Employee leave: employees, time-off requests, balances."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (id INTEGER PRIMARY KEY, name TEXT, picture TEXT, department TEXT,
    active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS requests (id INTEGER PRIMARY KEY, employee_id INTEGER, kind TEXT,
    first_day TEXT, days INTEGER, state TEXT DEFAULT 'to approve');
CREATE TABLE IF NOT EXISTS allowances (employee_id INTEGER PRIMARY KEY, days INTEGER);
"""

KINDS = ["vacation", "sick", "unpaid"]


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_employee(db, name, picture, department, allowance=25):
    employee_id = db.execute("INSERT INTO employees (name, picture, department) VALUES (?, ?, ?)",
                             (name, picture, department)).lastrowid
    db.execute("INSERT INTO allowances VALUES (?, ?)", (employee_id, allowance))
    return employee_id


def archive_employee(db, employee_id):
    db.execute("UPDATE employees SET active = 0 WHERE id = ?", (employee_id,))


def employee_field(db, archived=False):
    """The employee field of a time-off request: the employees it knows, by id."""
    rows = db.execute("SELECT id, name, picture FROM employees WHERE active = 1 OR ? ORDER BY name, id", (archived,))
    return {r["id"]: dict(r) for r in rows}


def new_request_form(db):
    """What the 'New time off' form offers."""
    return {"employees": list(employee_field(db).values()), "kinds": KINDS}


def create_request(db, employee_id, kind, first_day, days):
    if kind not in KINDS:
        raise ValueError("Unknown kind of time off")
    if employee_id not in employee_field(db):
        raise ValueError("Unknown employee")
    return db.execute("INSERT INTO requests (employee_id, kind, first_day, days) VALUES (?, ?, ?, ?)",
                      (employee_id, kind, first_day, days)).lastrowid


def approve(db, request_id):
    db.execute("UPDATE requests SET state = 'approved' WHERE id = ?", (request_id,))


def request_list(db):
    """Rows of the time-off list, newest first."""
    people = employee_field(db, archived=True)
    result = []
    for r in db.execute("SELECT * FROM requests ORDER BY first_day DESC, id DESC"):
        person = people.get(r["employee_id"], {"name": "", "picture": ""})
        result.append({"id": r["id"], "employee": person["name"], "picture": person["picture"],
                       "kind": r["kind"], "first_day": r["first_day"], "days": r["days"], "state": r["state"]})
    return result


def days_left(db, employee_id):
    allowed = db.execute("SELECT days FROM allowances WHERE employee_id = ?", (employee_id,)).fetchone()["days"]
    used = db.execute("SELECT COALESCE(SUM(days), 0) n FROM requests WHERE employee_id = ?"
                      " AND kind = 'vacation' AND state = 'approved'", (employee_id,)).fetchone()["n"]
    return allowed - used
