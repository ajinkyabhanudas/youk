"""Members and tiers of a publication with free and paid newsletters."""
import sqlite3

SCHEMA = """
CREATE TABLE settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE tiers (id INTEGER PRIMARY KEY, name TEXT NOT NULL, price INTEGER NOT NULL);
CREATE TABLE members (
    id INTEGER PRIMARY KEY, email TEXT UNIQUE NOT NULL, tier_id INTEGER NOT NULL REFERENCES tiers(id),
    source TEXT NOT NULL);
CREATE TABLE outbox (id INTEGER PRIMARY KEY, recipient TEXT, subject TEXT);
"""

# Where a signup can come from: the popup, a form in the theme, a form embedded elsewhere, or the API.
SOURCES = ("popup", "theme", "embed", "api")


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.execute("INSERT INTO settings (key, value) VALUES ('title', 'The Weekly'), ('button', 'Subscribe')")
    db.execute("INSERT INTO tiers (name, price) VALUES ('Free', 0)")
    return db


def get_setting(db, key):
    row = db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else None


def set_setting(db, key, value):
    db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, value))


def add_tier(db, name, price):
    return db.execute("INSERT INTO tiers (name, price) VALUES (?, ?)", (name, price)).lastrowid


def list_tiers(db):
    return [dict(row) for row in db.execute("SELECT * FROM tiers ORDER BY price, id")]


def signup_popup(db):
    """What visitors see when they press the subscribe button."""
    return {"title": get_setting(db, "title"), "button": get_setting(db, "button"), "tiers": list_tiers(db)}


def signup(db, email, tier_id, source="popup"):
    """Add a member and send the welcome email. All forms and the API end up here."""
    if source not in SOURCES:
        raise ValueError("unknown source")
    tier = db.execute("SELECT * FROM tiers WHERE id = ?", (tier_id,)).fetchone()
    if tier is None:
        raise ValueError("There is no such tier.")
    member_id = db.execute("INSERT INTO members (email, tier_id, source) VALUES (?, ?, ?)",
                           (email.lower(), tier_id, source)).lastrowid
    db.execute("INSERT INTO outbox (recipient, subject) VALUES (?, ?)",
               (email.lower(), f"Welcome to {get_setting(db, 'title')} ({tier['name']})"))
    return member_id


def list_members(db):
    rows = db.execute("SELECT m.id, m.email, m.source, t.name AS tier FROM members m"
                      " JOIN tiers t ON t.id = m.tier_id ORDER BY m.id")
    return [dict(row) for row in rows]


def settings_screen(db):
    """The lines of the publisher's membership settings screen."""
    return [f"Publication: {get_setting(db, 'title')}",
            f"Button text: {get_setting(db, 'button')}",
            "Tiers: " + ", ".join(tier["name"] for tier in list_tiers(db))]
