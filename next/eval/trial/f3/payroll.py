"""A small payroll app: employers manage staff, staff see their own page and payslips."""
import json
import sqlite3
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

SCHEMA = """
create table if not exists employees (id integer primary key, name text, email text, employer_id int, salary int, currency text);
create table if not exists payslips (id integer primary key, employee_id int, month text, gross int);
create table if not exists notifications (id integer primary key, employee_id int, body text);
create table if not exists raises (employee_id int, starts_on text, salary int, primary key (employee_id, starts_on));
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def first_paid_month(starts_on):
    """Pay is never split: a raise starting after the 1st counts from the next month."""
    if starts_on.day > 1:
        starts_on = starts_on.replace(day=1) + timedelta(days=32)
    return starts_on.strftime("%Y-%m")


def salary_for(db, employee_id, month):
    """The monthly salary for a month ("YYYY-MM"), counting raises that have started by its 1st."""
    first = date.fromisoformat(f"{month}-01").isoformat()
    row = db.execute("select salary from raises where employee_id=? and starts_on<=? order by starts_on desc limit 1",
                     (employee_id, first)).fetchone()
    if row is None:
        row = db.execute("select salary from employees where id=?", (employee_id,)).fetchone()
    return row["salary"]


def _check_raise(db, employer_id, employee_id, starts_on):
    """The employer must employ this person, and no payslip the raise would change may exist yet."""
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("no such employee for this employer")
    month = first_paid_month(starts_on)
    if db.execute("select 1 from payslips where employee_id=? and month>=?", (employee_id, month)).fetchone():
        raise ValueError(f"{month} is already paid; choose a later start date")


def add_raise(db, employer_id, employee_id, salary, starts_on):
    """Enters a new monthly salary from starts_on ("YYYY-MM-DD"). Entering the same date again replaces it."""
    start = date.fromisoformat(starts_on)
    if not isinstance(salary, int) or salary <= 0:
        raise ValueError("salary must be a positive whole number")
    _check_raise(db, employer_id, employee_id, start)
    db.execute("insert or replace into raises (employee_id, starts_on, salary) values (?,?,?)",
               (employee_id, start.isoformat(), salary))
    db.commit()


def cancel_raise(db, employer_id, employee_id, starts_on):
    """Removes a raise that has not been paid yet."""
    start = date.fromisoformat(starts_on)
    _check_raise(db, employer_id, employee_id, start)
    done = db.execute("delete from raises where employee_id=? and starts_on=?", (employee_id, start.isoformat()))
    if not done.rowcount:
        raise ValueError("no raise starts on that date")
    db.commit()


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in. Raises that have not taken effect are not shown."""
    me = db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    month = (today or date.today()).strftime("%Y-%m")
    return {**dict(me), "salary": salary_for(db, employee_id, month), "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


def run_payroll(db, employer_id, month):
    """Creates this month's payslips. Run by the employer near the end of the month."""
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        db.execute("insert into payslips (employee_id, month, gross) values (?,?,?)", (e["id"], month, salary_for(db, e["id"], month)))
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
