"""Public event websites: sites, events, registrations and the events page."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS sites (id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE IF NOT EXISTS site_options (site_id INTEGER, name TEXT, value INTEGER, UNIQUE (site_id, name));
CREATE TABLE IF NOT EXISTS events (id INTEGER PRIMARY KEY, site_id INTEGER, name TEXT, day TEXT,
    category TEXT, country TEXT, seats INTEGER, published INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS registrations (id INTEGER PRIMARY KEY, event_id INTEGER, email TEXT);
"""

NEW_SITE_OPTIONS = {"seats": True, "search_box": False, "filters": True, "sidebar": True}
ENOUGH_EVENTS = 10


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def create_site(db, title):
    site_id = db.execute("INSERT INTO sites (title) VALUES (?)", (title,)).lastrowid
    for name, value in NEW_SITE_OPTIONS.items():
        customise(db, site_id, name, value)
    return site_id


def customise(db, site_id, option, enabled):
    """Switch an option of the customise menu on or off."""
    if option not in NEW_SITE_OPTIONS:
        raise ValueError("Unknown option")
    db.execute("INSERT OR REPLACE INTO site_options VALUES (?, ?, ?)", (site_id, option, int(enabled)))


def options(db, site_id):
    rows = db.execute("SELECT name, value FROM site_options WHERE site_id = ?", (site_id,))
    return {r["name"]: bool(r["value"]) for r in rows}


def add_event(db, site_id, name, day, category, country, seats=100):
    return db.execute("INSERT INTO events (site_id, name, day, category, country, seats) VALUES (?, ?, ?, ?, ?, ?)",
                      (site_id, name, day, category, country, seats)).lastrowid


def unpublish(db, event_id):
    db.execute("UPDATE events SET published = 0 WHERE id = ?", (event_id,))


def seats_left(db, event_id):
    seats = db.execute("SELECT seats FROM events WHERE id = ?", (event_id,)).fetchone()["seats"]
    taken = db.execute("SELECT COUNT(*) n FROM registrations WHERE event_id = ?", (event_id,)).fetchone()["n"]
    return seats - taken


def register(db, event_id, email):
    if seats_left(db, event_id) <= 0:
        raise ValueError("Sold out")
    return db.execute("INSERT INTO registrations (event_id, email) VALUES (?, ?)", (event_id, email)).lastrowid


def events_page(db, site_id, category=None, country=None):
    """What the public events page shows, narrowed to a category or country if given."""
    shown = options(db, site_id)
    rows = db.execute("SELECT * FROM events WHERE site_id = ? AND published = 1 ORDER BY day, id",
                      (site_id,)).fetchall()
    events = [{"name": r["name"], "day": r["day"], "category": r["category"], "country": r["country"]} for r in rows]
    filters = {}
    worth_it = len(events) >= ENOUGH_EVENTS
    if shown.get("filters") and worth_it:
        filters = {key: sorted({e[key] for e in events if e[key]}) for key in ("category", "country")}
    if shown["seats"]:
        for event, row in zip(events, rows):
            event["seats_left"] = seats_left(db, row["id"])
    events = [e for e in events if category in (None, e["category"]) and country in (None, e["country"])]
    title = db.execute("SELECT title FROM sites WHERE id = ?", (site_id,)).fetchone()["title"]
    return {"title": title, "events": events, "search_box": shown["search_box"],
            "filters": filters, "sidebar": bool(shown.get("sidebar") and worth_it)}
