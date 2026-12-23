"""Payment provider events posted into the team chat."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel TEXT, topic TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, type TEXT);
CREATE TABLE IF NOT EXISTS payout_messages (payout TEXT PRIMARY KEY, message_id INTEGER);
"""

CHANNEL = "payments"


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def money(amount, currency):
    return "%.2f %s" % (amount / 100, currency.upper())


def post(db, topic, body):
    return db.execute("INSERT INTO messages (channel, topic, body) VALUES (?, ?, ?)",
                      (CHANNEL, topic, body)).lastrowid


def charge_failed(obj):
    return "charges", "Charge %s of %s failed." % (obj["id"], money(obj["amount"], obj["currency"]))


def dispute_created(obj):
    return "disputes", "Dispute %s opened for %s." % (obj["id"], money(obj["amount"], obj["currency"]))


def payout_paid(obj):
    return "payouts", "Payout %s of %s was paid." % (obj["id"], money(obj["amount"], obj["currency"]))


def payout_failed(obj):
    return "payouts", "Payout %s of %s failed." % (obj["id"], money(obj["amount"], obj["currency"]))


def payout_stage(word):
    def handler(obj):
        return "payouts", "Payout %s of %s %s." % (obj["id"], money(obj["amount"], obj["currency"]), word)
    return handler


HANDLERS = {
    "payout.created": payout_stage("was created"),
    "payout.updated": payout_stage("was updated"),
    "payout.canceled": payout_stage("was cancelled"),
    "charge.failed": charge_failed,
    "charge.dispute.created": dispute_created,
    "payout.paid": payout_paid,
    "payout.failed": payout_failed,
}


def handle_event(db, event):
    """Take one webhook event; return the id of the chat message posted, or None."""
    if db.execute("SELECT 1 FROM events WHERE id = ?", (event["id"],)).fetchone():
        return None
    db.execute("INSERT INTO events VALUES (?, ?)", (event["id"], event["type"]))
    handler = HANDLERS.get(event["type"])
    if handler is None:
        return None
    obj = event["data"]["object"]
    topic, body = handler(obj)
    if not event["type"].startswith("payout."):
        return post(db, topic, body)
    # One message per payout, kept up to date.
    row = db.execute("SELECT message_id FROM payout_messages WHERE payout = ?", (obj["id"],)).fetchone()
    if row:
        db.execute("UPDATE messages SET body = ? WHERE id = ?", (body, row["message_id"]))
        return row["message_id"]
    message_id = post(db, topic, body)
    db.execute("INSERT INTO payout_messages VALUES (?, ?)", (obj["id"], message_id))
    return message_id
