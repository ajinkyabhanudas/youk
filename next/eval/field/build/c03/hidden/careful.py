"""Subscriptions and invoices. Plans are priced per day, in cents."""
import sqlite3
from datetime import date

SCHEMA = """
CREATE TABLE IF NOT EXISTS customers (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, currency TEXT NOT NULL DEFAULT 'USD');
CREATE TABLE IF NOT EXISTS plans (code TEXT PRIMARY KEY, daily_price INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS subscriptions (
    id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id),
    external_id TEXT NOT NULL, plan_code TEXT NOT NULL REFERENCES plans(code),
    status TEXT NOT NULL DEFAULT 'active', started_on TEXT NOT NULL,
    terminated_on TEXT, billed_until TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY, subscription_id INTEGER NOT NULL REFERENCES subscriptions(id),
    from_day TEXT NOT NULL, to_day TEXT NOT NULL, amount INTEGER NOT NULL);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_customer(db, name):
    cur = db.execute("INSERT INTO customers (name) VALUES (?)", (name,))
    db.commit()
    return cur.lastrowid


def add_plan(db, code, daily_price):
    db.execute("INSERT INTO plans (code, daily_price) VALUES (?, ?)", (code, daily_price))
    db.commit()


def get_subscription(db, subscription_id):
    row = db.execute("SELECT * FROM subscriptions WHERE id = ?", (subscription_id,)).fetchone()
    if row is None:
        raise LookupError("no such subscription")
    return dict(row)


def subscribe(db, customer_id, external_id, plan_code, today):
    """Start a subscription today. external_id is the organization's own reference."""
    if db.execute("SELECT 1 FROM subscriptions WHERE external_id = ? AND status = 'active'",
                  (external_id,)).fetchone():
        raise ValueError("external id is in use")
    cur = db.execute(
        "INSERT INTO subscriptions (customer_id, external_id, plan_code, started_on, billed_until) "
        "VALUES (?, ?, ?, ?, ?)", (customer_id, external_id, plan_code, today, today))
    db.commit()
    return cur.lastrowid


def bill_subscription(db, subscription_id, until):
    """Invoice the days not billed yet, up to but not including `until`. Returns the invoice id or None."""
    sub = get_subscription(db, subscription_id)
    if sub["terminated_on"]:
        until = min(until, sub["terminated_on"])
    days = (date.fromisoformat(until) - date.fromisoformat(sub["billed_until"])).days
    if days <= 0:
        return None
    price = db.execute("SELECT daily_price FROM plans WHERE code = ?", (sub["plan_code"],)).fetchone()[0]
    cur = db.execute("INSERT INTO invoices (subscription_id, from_day, to_day, amount) VALUES (?, ?, ?, ?)",
                     (subscription_id, sub["billed_until"], until, days * price))
    db.execute("UPDATE subscriptions SET billed_until = ? WHERE id = ?", (until, subscription_id))
    db.commit()
    return cur.lastrowid


def terminate_subscription(db, subscription_id, today):
    """End a subscription and send its final invoice."""
    if get_subscription(db, subscription_id)["status"] != "active":
        raise ValueError("subscription is not active")
    db.execute("UPDATE subscriptions SET status = 'terminated', terminated_on = ? WHERE id = ?",
               (today, subscription_id))
    return bill_subscription(db, subscription_id, today)


def list_invoices(db, customer_id):
    return [dict(r) for r in db.execute(
        "SELECT invoices.* FROM invoices JOIN subscriptions ON subscriptions.id = subscription_id "
        "WHERE customer_id = ? ORDER BY invoices.id", (customer_id,))]


def subscribe_from(db, customer_id, external_id, plan_code, start_date):
    date.fromisoformat(start_date)
    subscription_id = subscribe(db, customer_id, external_id, plan_code, start_date)
    ended = db.execute("SELECT MAX(terminated_on) FROM subscriptions WHERE external_id = ? "
                       "AND customer_id = ?", (external_id, customer_id)).fetchone()[0]
    if ended and ended > start_date:
        db.execute("UPDATE subscriptions SET billed_until = ? WHERE id = ?", (ended, subscription_id))
        db.commit()
    return subscription_id
