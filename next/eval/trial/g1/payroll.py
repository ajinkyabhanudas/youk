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
create table if not exists raises (id integer primary key, employee_id int, salary int, starts_on text, unique (employee_id, starts_on));
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def schedule_raise(db, employer_id, employee_id, salary, starts_on):
    """Records a future salary, entered ahead of time. starts_on is an ISO date (YYYY-MM-DD).
    Payroll uses it from the first payslip month that starts on or after that date."""
    day = date.fromisoformat(starts_on).isoformat()
    if salary <= 0:
        raise ValueError("salary must be positive")
    if db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone() is None:
        raise ValueError(f"employee {employee_id} does not work for employer {employer_id}")
    db.execute("insert into raises (employee_id, salary, starts_on) values (?,?,?)", (employee_id, salary, day))
    db.commit()


def salary_on(db, employee_id, day):
    """The salary in force on an ISO date: the latest raise that has started by then, else the base salary."""
    row = db.execute(
        "select salary from raises where employee_id=? and starts_on<=? order by starts_on desc limit 1",
        (employee_id, day),
    ).fetchone()
    if row is not None:
        return row["salary"]
    return db.execute("select salary from employees where id=?", (employee_id,)).fetchone()["salary"]


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in. The salary shown is the one for the current pay month."""
    today = today or date.today().isoformat()
    me = db.execute("select name, currency from employees where id=?", (employee_id,)).fetchone()
    salary = salary_on(db, employee_id, today[:7] + "-01")
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    return {**dict(me), "salary": salary, "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


def run_payroll(db, employer_id, month):
    """Creates this month's payslips. Run by the employer near the end of the month.
    Each payslip uses the salary in force on the 1st of the month, so a raise dated mid-month
    starts on the following month's payslip and the month is never split."""
    first = date.fromisoformat(f"{month}-01").isoformat()
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        gross = salary_on(db, e["id"], first)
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
