"""A small payroll app: employers manage staff, staff see their own page and payslips."""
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


def salary_for(db, employee_id, month):
    """The monthly salary for "YYYY-MM". No pro-rating: a change counts from the first month beginning on or after it."""
    first = date.fromisoformat(f"{month}-01").isoformat()
    change = db.execute("select salary from salary_changes where employee_id=? and starts_on<=? "
                        "order by starts_on desc limit 1", (employee_id, first)).fetchone()
    if change:
        return change["salary"]
    return db.execute("select salary from employees where id=?", (employee_id,)).fetchone()["salary"]


def schedule_raise(db, employer_id, employee_id, salary, starts_on, today=None):
    """Employer enters a new salary ahead of time. Entering the same start date again replaces it."""
    start = date.fromisoformat(starts_on)
    if start < (today or date.today()):
        raise ValueError("the start date is in the past")
    if not isinstance(salary, int) or salary <= 0:
        raise ValueError("salary must be a positive whole number")
    _check_employer(db, employer_id, employee_id)
    _check_not_paid(db, employee_id, start)
    db.execute("insert or replace into salary_changes (employee_id, starts_on, salary) values (?,?,?)",
               (employee_id, start.isoformat(), salary))
    db.commit()


def cancel_raise(db, employer_id, employee_id, starts_on):
    """Removes a raise that payroll has not used yet."""
    _check_employer(db, employer_id, employee_id)
    _check_not_paid(db, employee_id, date.fromisoformat(starts_on))
    gone = db.execute("delete from salary_changes where employee_id=? and starts_on=?", (employee_id, starts_on))
    if not gone.rowcount:
        raise ValueError("no raise is scheduled for that date")
    db.commit()


def _check_employer(db, employer_id, employee_id):
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("no such employee for this employer")


def _check_not_paid(db, employee_id, start):
    months = start.year * 12 + start.month - 1 + (start.day > 1)  # first paid: the next 1st, or this one
    first_paid = f"{months // 12:04d}-{months % 12 + 1:02d}"
    if db.execute("select 1 from payslips where employee_id=? and month>=?", (employee_id, first_paid)).fetchone():
        raise ValueError(f"payroll for {first_paid} has already run")


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in."""
    me = dict(db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone())
    # Only this month's salary: a scheduled raise stays hidden from the employee until it is paid.
    me["salary"] = salary_for(db, employee_id, f"{today or date.today():%Y-%m}")
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    return {**me, "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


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
