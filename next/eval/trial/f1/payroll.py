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
create table if not exists salary_changes (id integer primary key, employee_id int, new_salary int, starts_on text,
    applied int not null default 0, unique (employee_id, starts_on));
"""


def connect(path="payroll.db"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def effective_month(starts_on):
    """The first month paid at the new salary. Months are never split: a start after the 1st waits for the next one."""
    year, month = starts_on.year, starts_on.month
    if starts_on.day > 1:
        year, month = (year + 1, 1) if month == 12 else (year, month + 1)
    return f"{year:04d}-{month:02d}"


def schedule_raise(db, employer_id, employee_id, new_salary, starts_on):
    """Enters a new salary ahead of time; starts_on is "YYYY-MM-DD". The same date again replaces the earlier entry.
    Returns the first month that will be paid at the new salary."""
    month = effective_month(date.fromisoformat(starts_on))
    starts_on = date.fromisoformat(starts_on).isoformat()
    if not isinstance(new_salary, int) or new_salary <= 0:
        raise ValueError("the new salary must be a whole number above zero")
    if not db.execute("select 1 from employees where id=? and employer_id=?", (employee_id, employer_id)).fetchone():
        raise ValueError("no such employee for this employer")
    if db.execute("select 1 from payslips where employee_id=? and month>=?", (employee_id, month)).fetchone():
        raise ValueError(f"payroll for {month} has already been run")
    db.execute("""insert into salary_changes (employee_id, new_salary, starts_on) values (?,?,?)
        on conflict (employee_id, starts_on) do update set new_salary=excluded.new_salary, applied=0""",
               (employee_id, new_salary, starts_on))
    db.commit()
    return month


def scheduled_raises(db, employer_id):
    """The employer's raises that have not yet become the employee's salary."""
    rows = db.execute("""select c.id, c.employee_id, e.name, c.new_salary, c.starts_on from salary_changes c
        join employees e on e.id=c.employee_id where e.employer_id=? and c.applied=0
        order by c.starts_on, c.employee_id""", (employer_id,)).fetchall()
    return [dict(r) for r in rows]


def cancel_raise(db, employer_id, raise_id):
    done = db.execute("""delete from salary_changes where id=? and applied=0
        and employee_id in (select id from employees where employer_id=?)""", (raise_id, employer_id))
    db.commit()
    if not done.rowcount:
        raise ValueError("no scheduled raise with that id for this employer")


def salary_on(db, employee_id, day):
    """The salary in force on day ("YYYY-MM-DD"): the latest raise due by then, else the one on the employee."""
    due = db.execute("""select new_salary from salary_changes where employee_id=? and applied=0 and starts_on<=?
        order by starts_on desc limit 1""", (employee_id, day)).fetchone()
    return due[0] if due else db.execute("select salary from employees where id=?", (employee_id,)).fetchone()[0]


def my_page(db, employee_id, today=None):
    """What an employee sees when they log in."""
    today = today or date.today()
    me = db.execute("select name, salary, currency from employees where id=?", (employee_id,)).fetchone()
    slips = db.execute("select month, gross from payslips where employee_id=? order by month", (employee_id,)).fetchall()
    notes = db.execute("select body from notifications where employee_id=?", (employee_id,)).fetchall()
    salary = salary_on(db, employee_id, today.replace(day=1).isoformat())
    return {**dict(me), "salary": salary, "payslips": [dict(s) for s in slips], "notifications": [n["body"] for n in notes]}


def run_payroll(db, employer_id, month, today=None):
    """Creates this month's payslips. Run by the employer near the end of the month."""
    first = date.fromisoformat(f"{month}-01").isoformat()
    # A payroll run ahead of time must not change the salary on record before the raise has started.
    started = min(first, (today or date.today()).isoformat())
    for e in db.execute("select id from employees where employer_id=?", (employer_id,)).fetchall():
        db.execute("insert into payslips (employee_id, month, gross) values (?,?,?)",
                   (e["id"], month, salary_on(db, e["id"], first)))
        db.execute("update employees set salary=? where id=?", (salary_on(db, e["id"], started), e["id"]))
        db.execute("update salary_changes set applied=1 where employee_id=? and starts_on<=?", (e["id"], started))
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
