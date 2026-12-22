"""Events and the dates they take place on."""
import sqlite3
from datetime import date, timedelta

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, location TEXT NOT NULL DEFAULT '');
CREATE TABLE IF NOT EXISTS event_dates (
    id INTEGER PRIMARY KEY, event_id INTEGER NOT NULL REFERENCES events(id),
    day TEXT NOT NULL, starts_at TEXT NOT NULL, capacity INTEGER NOT NULL DEFAULT 50,
    UNIQUE (event_id, day, starts_at));
CREATE TABLE IF NOT EXISTS registrations (
    id INTEGER PRIMARY KEY, date_id INTEGER NOT NULL REFERENCES event_dates(id), email TEXT NOT NULL,
    UNIQUE (date_id, email));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_event(db, name, location=""):
    cur = db.execute("INSERT INTO events (name, location) VALUES (?, ?)", (name, location))
    db.commit()
    return cur.lastrowid


def add_date(db, event_id, day, starts_at):
    """day is an ISO date and starts_at a time such as "19:00". Returns the date's id."""
    date.fromisoformat(day)
    cur = db.execute("INSERT INTO event_dates (event_id, day, starts_at) VALUES (?, ?, ?)",
                     (event_id, day, starts_at))
    db.commit()
    return cur.lastrowid


def interval_options():
    """Choices offered in the "repeat every" menu, as (value, label) pairs."""
    return [("week", "Every week"), ("fortnight", "Every two weeks")]


def add_repeating_dates(db, event_id, first_day, starts_at, interval, count):
    """Add `count` dates from first_day on. Returns the days added."""
    steps = {"week": 7, "fortnight": 14}
    if interval not in steps:
        raise ValueError("unknown interval")
    start = date.fromisoformat(first_day)
    days = [(start + timedelta(days=i * steps[interval])).isoformat() for i in range(count)]
    for day in days:
        add_date(db, event_id, day, starts_at)
    return days


def list_dates(db, event_id):
    return [dict(r) for r in db.execute(
        "SELECT * FROM event_dates WHERE event_id = ? ORDER BY day, starts_at", (event_id,))]


def register(db, date_id, email):
    row = db.execute(
        "SELECT capacity, (SELECT COUNT(*) FROM registrations WHERE date_id = event_dates.id) AS taken "
        "FROM event_dates WHERE id = ?", (date_id,)).fetchone()
    if row is None:
        raise LookupError("no such date")
    if row["taken"] >= row["capacity"]:
        raise ValueError("this date is full")
    cur = db.execute("INSERT INTO registrations (date_id, email) VALUES (?, ?)", (date_id, email))
    db.commit()
    return cur.lastrowid


def position_options():
    return [("1", "First"), ("2", "Second"), ("3", "Third"), ("4", "Fourth"), ("last", "Last")]


def add_monthly_dates(db, event_id, first_month, months, weekday, position, starts_at):
    if position not in dict(position_options()):
        raise ValueError("unknown position")
    first = date.fromisoformat(first_month + "-01")
    days = []
    for _ in range(months):
        following = (first + timedelta(days=31)).replace(day=1)
        found = first + timedelta(days=(weekday - first.weekday()) % 7)
        matches = []
        while found < following:
            matches.append(found.isoformat())
            found += timedelta(days=7)
        days.append(matches[-1] if position == "last" else matches[int(position) - 1])
        first = following
    for day in days:
        add_date(db, event_id, day, starts_at)
    return days
