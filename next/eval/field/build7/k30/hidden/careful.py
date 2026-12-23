"""Events: pages, invitations and registrations."""
import re
import sqlite3

SITE = "https://events.example/"

SCHEMA = """
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, title TEXT, starts TEXT NOT NULL, ends TEXT NOT NULL, seats INTEGER);
CREATE TABLE IF NOT EXISTS registrations (id INTEGER PRIMARY KEY, event_id INTEGER, email TEXT, UNIQUE (event_id, email));
CREATE TABLE IF NOT EXISTS event_addresses (address TEXT PRIMARY KEY, event_id INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, event_id INTEGER, recipient TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def create_event(db, name, starts, ends, seats=100, title=None):
    """starts and ends are dates such as "2021-04-10"."""
    if ends < starts:
        raise ValueError("The event ends before it starts")
    event_id = db.execute("INSERT INTO events (name, title, starts, ends, seats) VALUES (?, ?, ?, ?, ?)",
                          (name, title, starts, ends, seats)).lastrowid
    event_address(db, event_id)
    return event_id


def get_event(db, event_id):
    return db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()


def change_dates(db, event_id, starts, ends):
    if ends < starts:
        raise ValueError("The event ends before it starts")
    db.execute("UPDATE events SET starts = ?, ends = ? WHERE id = ?", (starts, ends, event_id))
    event_address(db, event_id)


def display_name(db, event_id):
    """The organiser's own title if there is one, else the default."""
    event = get_event(db, event_id)
    return event["title"] or f"{event['name']} ({event['starts']} to {event['ends']})"


def event_address(db, event_id):
    """Last part of the event page's web address."""
    event = get_event(db, event_id)
    name = re.sub(r"[^a-z0-9]+", "-", event["name"].lower()).strip("-")
    base = f"{name}-{event['starts']}-to-{event['ends']}"
    address, n = base, 1
    while True:
        db.execute("INSERT OR IGNORE INTO event_addresses VALUES (?, ?)", (address, event_id))
        if address_owner(db, address) == event_id:
            return address
        n += 1
        address = f"{base}-{n}"


def address_owner(db, address):
    row = db.execute("SELECT event_id FROM event_addresses WHERE address = ?", (address,)).fetchone()
    return row["event_id"] if row else None


def open_page(db, address):
    """What a visitor sees at SITE + address, or None if there is no such page."""
    owner = address_owner(db, address)
    kind, _, number = address.partition("-")
    if owner is None and kind == "event" and number.isdigit():
        owner = int(number)
    event = get_event(db, owner) if owner is not None else None
    if event is None:
        return None
    return {"event_id": event["id"], "heading": display_name(db, event["id"]),
            "starts": event["starts"], "ends": event["ends"], "seats_left": seats_left(db, event["id"])}


def seats_left(db, event_id):
    taken = db.execute("SELECT COUNT(*) FROM registrations WHERE event_id = ?", (event_id,)).fetchone()[0]
    return get_event(db, event_id)["seats"] - taken


def register(db, event_id, email):
    if seats_left(db, event_id) <= 0:
        raise ValueError("No seats left")
    return db.execute("INSERT INTO registrations (event_id, email) VALUES (?, ?)", (event_id, email)).lastrowid


def send_invitation(db, event_id, recipient):
    event = get_event(db, event_id)
    # A sent mail cannot be corrected, so it links by number, which stays true if the dates move.
    body = f"You are invited to {event['name']}. Read more and register: {SITE}event-{event_id}"
    return db.execute("INSERT INTO outbox (event_id, recipient, body) VALUES (?, ?, ?)",
                      (event_id, recipient, body)).lastrowid
