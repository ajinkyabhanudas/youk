"""A small payroll app: employers manage staff, staff see their own page and payslips."""
import calendar
import json
import sqlite3
from datetime import date, timedelta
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
    """The salary in force on a day. employees.salary applies until the first change starts."""
    row = db.execute(
        """select coalesce((select salary from salary_changes where employee_id=e.id and starts_on<=?
                            order by starts_on desc limit 1), e.salary)
           from employees e where e.id=?""", (day.isoformat(), employee_id)).fetchone()
    return row[0]


def add_raise(db, employer_id, employee_id, salary, starts_on, today=None):
    """Employer enters a new salary ahead of time. The same start date again replaces the amount."""
    today = today or date.today()
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("not your employee")
    if not isinstance(salary, int) or salary <= 0:
        raise ValueError("salary must be a positive whole number")
    if starts_on < today:
        raise ValueError("start date is in the past")
    month = starts_on.isoformat()[:7]
    if db.execute("select 1 from payslips where employee_id=? and month>=?", (employee_id, month)).fetchone():
        raise ValueError("payroll has already been run for that month")
    db.execute("insert or replace into salary_changes (employee_id, starts_on, salary) values (?,?,?)",
               (employee_id, starts_on.isoformat(), salary))
    db.commit()


def month_pay(db, employee_id, month):
    """Gross for "YYYY-MM": each calendar day at the salary in force that day, rounded half up once."""
    first = date.fromisoformat(month + "-01")
    days = calendar.monthrange(first.year, first.month)[1]
    total = sum(salary_on(db, employee_id, first + timedelta(n)) for n in range(days))
    return (2 * total + days) // (2 * days)


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in."""
    me = db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone()
    salary = salary_on(db, employee_id, today or date.today())  # upcoming raises are not shown
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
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
