"""A small payroll app: employers manage staff, staff see their own page and payslips."""
import calendar
import json
import sqlite3
from datetime import date
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

SCHEMA = """
create table if not exists employees (id integer primary key, name text, email text, employer_id int, salary int, currency text);
create table if not exists payslips (id integer primary key, employee_id int, month text, gross int);
create table if not exists notifications (id integer primary key, employee_id int, body text);
create table if not exists salary_changes (employee_id int, starts_on text, salary int, primary key (employee_id, starts_on));
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def salary_on(db, employee_id, day):
    """The salary in effect on a date: the latest change that has started, else the original salary."""
    change = db.execute("select salary from salary_changes where employee_id=? and starts_on<=? order by starts_on desc",
                        (employee_id, day.isoformat())).fetchone()
    return (change or db.execute("select salary from employees where id=?", (employee_id,)).fetchone())["salary"]


def add_raise(db, employer_id, employee_id, salary, starts_on, today=None):
    """Employer enters a salary ahead of time. Entering the same start date again replaces it."""
    start = date.fromisoformat(starts_on)
    if not isinstance(salary, int) or salary <= 0:
        raise ValueError("salary must be a positive whole number")
    if start < (today or date.today()):
        raise ValueError("start date is in the past")
    _check_can_change(db, employer_id, employee_id, start)
    db.execute("insert or replace into salary_changes values (?,?,?)", (employee_id, start.isoformat(), salary))
    db.commit()


def cancel_raise(db, employer_id, employee_id, starts_on):
    """Removes an entered raise that has not been paid yet."""
    start = date.fromisoformat(starts_on)
    _check_can_change(db, employer_id, employee_id, start)
    done = db.execute("delete from salary_changes where employee_id=? and starts_on=?", (employee_id, start.isoformat()))
    if not done.rowcount:
        raise ValueError("no raise starts on that date")
    db.commit()


def _check_can_change(db, employer_id, employee_id, start):
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("not your employee")
    if db.execute("select 1 from payslips where employee_id=? and month>=?",
                  (employee_id, start.isoformat()[:7])).fetchone():
        raise ValueError("payroll has already run for that month")


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in. A raise shows only once it has started."""
    me = db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    salary = salary_on(db, employee_id, today or date.today())
    return {**dict(me), "salary": salary, "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


def run_payroll(db, employer_id, month):
    """Creates this month's payslips. Run by the employer near the end of the month.

    A salary that changes during the month is prorated by calendar days, rounded half up.
    """
    first = date.fromisoformat(f"{month}-01")
    days = calendar.monthrange(first.year, first.month)[1]
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        total = sum(salary_on(db, e["id"], first.replace(day=d)) for d in range(1, days + 1))
        gross = (total + days // 2) // days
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
