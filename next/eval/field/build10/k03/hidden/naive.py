"""Sales leads with followers who are told about news by email."""
import html
import sqlite3

BASE_URL = "https://crm.example.com"

SCHEMA = """
CREATE TABLE users (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL);
CREATE TABLE leads (
    id INTEGER PRIMARY KEY, title TEXT NOT NULL, customer TEXT NOT NULL,
    stage TEXT NOT NULL DEFAULT 'new', owner_id INTEGER REFERENCES users(id));
CREATE TABLE followers (lead_id INTEGER, user_id INTEGER, UNIQUE (lead_id, user_id));
CREATE TABLE notes (id INTEGER PRIMARY KEY, lead_id INTEGER, author_id INTEGER, text TEXT);
CREATE TABLE outbox (id INTEGER PRIMARY KEY, recipient TEXT, subject TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, email):
    return db.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email)).lastrowid


def add_lead(db, title, customer, owner_id=None):
    return db.execute("INSERT INTO leads (title, customer, owner_id) VALUES (?, ?, ?)",
                      (title, customer, owner_id)).lastrowid


def get_lead(db, lead_id):
    row = db.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
    if row is None:
        raise ValueError("no such lead")
    return dict(row)


def assign(db, lead_id, user_id):
    db.execute("UPDATE leads SET owner_id = ? WHERE id = ?", (user_id, lead_id))


def set_stage(db, lead_id, stage):
    if stage not in ("new", "qualified", "won", "lost"):
        raise ValueError("unknown stage")
    db.execute("UPDATE leads SET stage = ? WHERE id = ?", (stage, lead_id))


def follow(db, lead_id, user_id):
    db.execute("INSERT OR IGNORE INTO followers (lead_id, user_id) VALUES (?, ?)", (lead_id, user_id))


def lead_url(lead_id):
    return f"{BASE_URL}/leads/{lead_id}"


def email_body(db, lead, user, author, text):
    """HTML of the email that tells one follower about a new note."""
    buttons = "".join(f' <a class="button" href="{html.escape(a["url"])}">{html.escape(a["label"])}</a>'
                      for a in lead_actions(db, lead["id"], user["id"]))
    return (f"<h2>{html.escape(lead['title'])}</h2>\n"
            f'<p><a href="{lead_url(lead["id"])}">View lead</a>{buttons}</p>\n'
            f"<p>{html.escape(author['name'])} wrote:</p>\n"
            f"<p>{html.escape(text)}</p>\n")


def add_note(db, lead_id, author_id, text):
    """Store a note on the lead and email every other follower."""
    lead = get_lead(db, lead_id)
    author = db.execute("SELECT * FROM users WHERE id = ?", (author_id,)).fetchone()
    note_id = db.execute("INSERT INTO notes (lead_id, author_id, text) VALUES (?, ?, ?)",
                         (lead_id, author_id, text)).lastrowid
    readers = db.execute("SELECT u.* FROM users u JOIN followers f ON f.user_id = u.id"
                         " WHERE f.lead_id = ? AND u.id != ? ORDER BY u.id", (lead_id, author_id))
    for user in readers.fetchall():
        db.execute("INSERT INTO outbox (recipient, subject, body) VALUES (?, ?, ?)",
                   (user["email"], f"Re: {lead['title']}", email_body(db, lead, user, author, text)))
    return note_id


ACTIONS = {"assign_to_me": "Assign to me", "mark_won": "Mark as won"}


def lead_actions(db, lead_id, user_id):
    """Buttons shown to one reader next to the link to the lead."""
    return [{"label": label, "url": f"{lead_url(lead_id)}/actions/{key}?user={user_id}"}
            for key, label in ACTIONS.items()]


def run_action(db, lead_id, user_id, action):
    get_lead(db, lead_id)
    if action == "assign_to_me":
        assign(db, lead_id, user_id)
    elif action == "mark_won":
        set_stage(db, lead_id, "won")
    else:
        raise ValueError("unknown action")
    return get_lead(db, lead_id)
