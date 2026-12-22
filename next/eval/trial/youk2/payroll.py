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
create table if not exists raises (id integer primary key, employee_id int, salary int, effective_from text,
    unique (employee_id, effective_from));
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def salary_on(db, employee_id, day):
    """The monthly salary in force on a date: the latest raise that has started, else the starting salary."""
    row = db.execute("select salary from raises where employee_id=? and effective_from<=? "
                     "order by effective_from desc limit 1", (employee_id, day.isoformat())).fetchone()
    if row is None:
        row = db.execute("select salary from employees where id=?", (employee_id,)).fetchone()
    return row["salary"]


def _check_can_change(db, employer_id, employee_id, start, today):
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("no such employee for this employer")
    if start < today:
        raise ValueError("the start date is in the past")
    if db.execute("select 1 from payslips where employee_id=? and month>=?",
                  (employee_id, start.isoformat()[:7])).fetchone():
        raise ValueError("payroll has already run for that month")


def schedule_raise(db, employer_id, employee_id, salary, effective_from, today=None):
    """An employer enters a new monthly salary and the date (YYYY-MM-DD) it starts.

    Entering the same date again replaces the earlier entry.
    """
    start = date.fromisoformat(effective_from)
    _check_can_change(db, employer_id, employee_id, start, today or date.today())
    if not isinstance(salary, int):
        raise ValueError("salary must be a whole number")
    before = salary_on(db, employee_id, date.fromordinal(start.toordinal() - 1))
    later = db.execute("select min(salary) as salary from raises where employee_id=? and effective_from>?",
                       (employee_id, start.isoformat())).fetchone()["salary"]
    if salary <= before or (later is not None and salary >= later):
        raise ValueError("a raise must be above the salary before it and below any later raise")
    db.execute("insert or replace into raises (employee_id, salary, effective_from) values (?,?,?)",
               (employee_id, salary, start.isoformat()))
    db.commit()


def cancel_raise(db, employer_id, employee_id, effective_from, today=None):
    """Removes a raise that has not started or been paid."""
    start = date.fromisoformat(effective_from)
    _check_can_change(db, employer_id, employee_id, start, today or date.today())
    cur = db.execute("delete from raises where employee_id=? and effective_from=?", (employee_id, start.isoformat()))
    if not cur.rowcount:
        raise ValueError("no raise starts on that date")
    db.commit()


def gross_for_month(db, employee_id, month):
    """Each calendar day is paid at the salary in force that day; the total is rounded half up."""
    first = date.fromisoformat(month + "-01")
    days = monthrange(first.year, first.month)[1]
    total = sum(salary_on(db, employee_id, first.replace(day=d)) for d in range(1, days + 1))
    return (2 * total + days) // (2 * days)


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in."""
    me = db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    salary = salary_on(db, employee_id, today or date.today())
    return {**dict(me), "salary": salary, "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


def run_payroll(db, employer_id, month):
    """Creates this month's payslips. Run by the employer near the end of the month."""
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        db.execute("insert into payslips (employee_id, month, gross) values (?,?,?)", (e["id"], month, gross_for_month(db, e["id"], month)))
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
