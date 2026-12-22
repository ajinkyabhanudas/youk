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


def schedule_raise(db, employer_id, employee_id, salary, starts_on):
    """The employer sets a new monthly salary from a date ("YYYY-MM-DD"). Same date again replaces it."""
    day = date.fromisoformat(starts_on)
    if not isinstance(salary, int) or salary <= 0:
        raise ValueError("salary must be a positive whole number")
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("no such employee for this employer")
    month = day.isoformat()[:7]
    if db.execute("select 1 from payslips where employee_id=? and month>=?", (employee_id, month)).fetchone():
        raise ValueError(f"payroll has already run for {month} or later")
    db.execute("insert or replace into salary_changes (employee_id, starts_on, salary) values (?,?,?)",
               (employee_id, day.isoformat(), salary))
    db.commit()


def salary_on(db, employee_id, day):
    """The monthly salary in effect on a date: the latest change started by then, else the original."""
    change = db.execute("select salary from salary_changes where employee_id=? and starts_on<=? order by starts_on desc",
                        (employee_id, day.isoformat())).fetchone()
    if change:
        return change["salary"]
    return db.execute("select salary from employees where id=?", (employee_id,)).fetchone()["salary"]


def month_gross(db, employee_id, month):
    """Gross pay for "YYYY-MM", pro-rated by calendar day if the salary changes within it."""
    year, number = map(int, month.split("-"))
    days = calendar.monthrange(year, number)[1]
    total = sum(salary_on(db, employee_id, date(year, number, d)) for d in range(1, days + 1))
    return (2 * total + days) // (2 * days)  # nearest whole unit, halves up


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in."""
    me = db.execute("select name, currency from employees where id=?", (employee_id,)).fetchone()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    salary = salary_on(db, employee_id, today or date.today())  # upcoming raises stay private
    return {**dict(me), "salary": salary, "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


def run_payroll(db, employer_id, month):
    """Creates this month's payslips. Run by the employer near the end of the month."""
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        db.execute("insert into payslips (employee_id, month, gross) values (?,?,?)", (e["id"], month, month_gross(db, e["id"], month)))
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
