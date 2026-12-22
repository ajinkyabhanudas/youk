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
create table if not exists raises (id integer primary key, employee_id int, effective_date text, salary int);
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def my_page(db, employee_id):
    """What an employee sees when they log in."""
    me = db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    return {**dict(me), "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


def schedule_raise(db, employee_id, effective_date, salary):
    """Records a future (or past) salary change. effective_date is an ISO date, e.g. "2026-04-01"."""
    date.fromisoformat(effective_date)  # raises ValueError on a bad date
    if salary <= 0:
        raise ValueError("salary must be positive")
    if db.execute("select 1 from employees where id=?", (employee_id,)).fetchone() is None:
        raise ValueError(f"no employee {employee_id}")
    db.execute("insert into raises (employee_id, effective_date, salary) values (?,?,?)",
               (employee_id, effective_date, salary))
    db.commit()


def salary_on(db, employee_id, on_date):
    """Salary in effect on on_date: the latest raise taking effect on or before it, else the base salary."""
    row = db.execute(
        "select salary from raises where employee_id=? and effective_date<=? "
        "order by effective_date desc, id desc limit 1",
        (employee_id, on_date.isoformat()),
    ).fetchone()
    if row is not None:
        return row["salary"]
    return db.execute("select salary from employees where id=?", (employee_id,)).fetchone()["salary"]


def run_payroll(db, employer_id, month):
    """Creates this month's payslips. Run by the employer near the end of the month.

    Each payslip uses the salary in effect on the last day of the month (no proration).
    """
    year, mon = map(int, month.split("-"))
    month_end = date(year, mon, calendar.monthrange(year, mon)[1])
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        gross = salary_on(db, e["id"], month_end)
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
