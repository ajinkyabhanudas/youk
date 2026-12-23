"""A small payroll app: employers manage staff, staff see their own page and payslips."""
import json
import sqlite3
from datetime import date, datetime
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

SCHEMA = """
create table if not exists employees (id integer primary key, name text, email text, employer_id int, salary int, currency text);
create table if not exists payslips (id integer primary key, employee_id int, month text, gross int);
create table if not exists notifications (id integer primary key, employee_id int, body text);
create table if not exists raises (id integer primary key, employee_id int, salary int, effective text,
    unique (employee_id, effective));
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_raise(db, employer_id, employee_id, salary, effective):
    """An employer enters a future salary change. `effective` is a date or 'YYYY-MM-DD'."""
    if not isinstance(salary, int) or isinstance(salary, bool) or salary <= 0:
        raise ValueError(f"salary must be a positive whole number, got {salary!r}")
    effective = effective.isoformat() if isinstance(effective, date) else date.fromisoformat(effective).isoformat()
    if db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone() is None:
        raise PermissionError(f"employee {employee_id} is not employed by employer {employer_id}")
    db.execute("insert into raises (employee_id, salary, effective) values (?,?,?)", (employee_id, salary, effective))
    db.commit()


def salary_on(db, employee_id, day):
    """Salary in effect on `day` ('YYYY-MM-DD'): the latest raise that has taken effect, else the starting salary."""
    raise_ = db.execute(
        "select salary from raises where employee_id=? and effective<=? order by effective desc limit 1",
        (employee_id, day),
    ).fetchone()
    if raise_ is not None:
        return raise_["salary"]
    return db.execute("select salary from employees where id=?", (employee_id,)).fetchone()["salary"]


def my_page(db, employee_id, on=None):
    """What an employee sees when they log in. Salary is the one in effect on `on` (default today)."""
    me = db.execute("select name, currency from employees where id=?", (employee_id,)).fetchone()
    day = (on or datetime.now().astimezone().date()).isoformat()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    return {**dict(me), "salary": salary_on(db, employee_id, day), "payslips": [dict(s) for s in slips],
            "notifications": [n["body"] for n in notes]}


def run_payroll(db, employer_id, month):
    """Creates this month's payslips. Run by the employer near the end of the month.

    The whole month is paid at the salary in effect on its first day, so a raise that takes effect
    mid-month starts with the following month's payslip.
    """
    first_day = date.fromisoformat(month + "-01").isoformat()
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        gross = salary_on(db, e["id"], first_day)
        db.execute("insert into payslips (employee_id, month, gross) values (?,?,?)", (e["id"], month, gross))
    db.commit()


class App(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        body = my_page(connect(), int(parse_qs(url.query)["employee"][0]))
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(body).encode())


if __name__ == "__main__":
    HTTPServer(("", 8000), App).serve_forever()
