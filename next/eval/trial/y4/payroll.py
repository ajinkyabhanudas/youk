"""A small payroll app: employers manage staff, staff see their own page and payslips."""
import json
import sqlite3
from calendar import monthrange
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

SCHEMA = """
create table if not exists employees (id integer primary key, name text, email text, employer_id int, salary int, currency text);
create table if not exists payslips (id integer primary key, employee_id int, month text, gross int);
create table if not exists notifications (id integer primary key, employee_id int, body text);
create table if not exists salary_changes (employee_id int, starts text, salary int, primary key (employee_id, starts));
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def salary_on(db, employee_id, day):
    """The monthly salary in effect on a date. employees.salary applies until the first raise starts."""
    row = db.execute(
        "select coalesce((select salary from salary_changes where employee_id=e.id and starts<=? "
        "order by starts desc limit 1), e.salary) from employees e where e.id=?",
        (day.isoformat(), employee_id),
    ).fetchone()
    return row[0]


def _check_can_change(db, employer_id, employee_id, starts):
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("no such employee for this employer")
    month = starts.isoformat()[:7]
    if db.execute("select 1 from payslips where employee_id=? and month>=?", (employee_id, month)).fetchone():
        raise ValueError(f"{month} or a later month already has a payslip; pick a later start date")


def add_raise(db, employer_id, employee_id, salary, starts):
    """Enters a new monthly salary from the date `starts`. Entering the same date again replaces it."""
    _check_can_change(db, employer_id, employee_id, starts)
    if not isinstance(salary, int) or salary <= 0:
        raise ValueError("salary must be a positive whole number")
    db.execute("insert or replace into salary_changes (employee_id, starts, salary) values (?,?,?)",
               (employee_id, starts.isoformat(), salary))
    db.commit()


def cancel_raise(db, employer_id, employee_id, starts):
    """Withdraws a raise that no payslip covers yet."""
    _check_can_change(db, employer_id, employee_id, starts)
    done = db.execute("delete from salary_changes where employee_id=? and starts=?", (employee_id, starts.isoformat()))
    if not done.rowcount:
        raise ValueError("no raise starts on that date")
    db.commit()


def month_pay(db, employee_id, month):
    """Gross pay for "YYYY-MM": each calendar day at that day's salary, rounded once, halves up."""
    first = date.fromisoformat(f"{month}-01")
    days = monthrange(first.year, first.month)[1]
    total = sum(salary_on(db, employee_id, first.replace(day=d)) for d in range(1, days + 1))
    return (total + days // 2) // days


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in. A raise that has not started is not shown."""
    me = db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    salary = salary_on(db, employee_id, today or date.today())
    return {**dict(me), "salary": salary, "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


def run_payroll(db, employer_id, month):
    """Creates this month's payslips. Run by the employer near the end of the month."""
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        db.execute("insert into payslips (employee_id, month, gross) values (?,?,?)", (e["id"], month, month_pay(db, e["id"], month)))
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
