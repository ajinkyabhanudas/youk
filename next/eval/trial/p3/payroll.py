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
create table if not exists raises (employee_id int, start_date text, salary int, primary key (employee_id, start_date));
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def salary_on(db, employee_id, day):
    """The monthly salary in force on a given day: the latest raise started by then, else the original salary."""
    row = db.execute("select salary from raises where employee_id=? and start_date<=? order by start_date desc limit 1",
                     (employee_id, day.isoformat())).fetchone()
    if row is None:
        row = db.execute("select salary from employees where id=?", (employee_id,)).fetchone()
    return row["salary"]


def schedule_raise(db, employer_id, employee_id, salary, start_date, today=None):
    """An employer enters a new monthly salary that starts on a future date ("YYYY-MM-DD").

    Entering the same start date again replaces the earlier entry.
    """
    today = today or date.today()
    start = date.fromisoformat(start_date)
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("no such employee for this employer")
    if not isinstance(salary, int) or salary <= 0:
        raise ValueError("salary must be a positive whole number")
    if start <= today:
        raise ValueError("start date must be in the future")
    if db.execute("select 1 from payslips where employee_id=? and month>=?",
                  (employee_id, start.isoformat()[:7])).fetchone():
        raise ValueError("payroll has already been run for that month")
    db.execute("insert or replace into raises (employee_id, start_date, salary) values (?,?,?)",
               (employee_id, start.isoformat(), salary))
    db.commit()


def month_gross(db, employee_id, month):
    """Gross pay for "YYYY-MM", prorated by calendar day if the salary changes during the month."""
    year, number = map(int, month.split("-"))
    days = calendar.monthrange(year, number)[1]
    total = sum(salary_on(db, employee_id, date(year, number, d)) for d in range(1, days + 1))
    return (2 * total + days) // (2 * days)  # nearest whole unit, halves up


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in. Raises that have not started yet are not shown."""
    me = db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    salary = salary_on(db, employee_id, today or date.today())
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
