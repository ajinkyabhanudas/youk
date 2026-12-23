"""Installing the apps of a modular business suite, and the forms they add."""
import sqlite3

SCHEMA = """
CREATE TABLE installed (name TEXT PRIMARY KEY);
CREATE TABLE users (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL,
    notifications TEXT NOT NULL DEFAULT 'email', bot_state TEXT NOT NULL DEFAULT 'not started');
CREATE TABLE employees (id INTEGER PRIMARY KEY, user_id INTEGER, job TEXT NOT NULL);
CREATE TABLE chat (id INTEGER PRIMARY KEY, user_id INTEGER, sender TEXT, text TEXT);
"""

# Every app that can be installed, with the apps it needs. Apps it "brings" are installed
# along with it but are not needed by it, so they can be removed again on their own.
CATALOG = {
    "contacts": {"title": "Contacts", "depends": []},
    "chat": {"title": "Chat", "depends": []},
    "chat_bot": {"title": "Chat assistant bot", "depends": ["chat"]},
    "hr": {"title": "Employees", "depends": ["contacts", "chat"], "brings": ["chat_bot"]},
    "hr_leave": {"title": "Time off", "depends": ["hr"]},
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def installed(db):
    return {row["name"] for row in db.execute("SELECT name FROM installed")}


def install(db, name):
    """Install an app after the apps it needs. Returns the names newly installed, in order."""
    if name not in CATALOG:
        raise ValueError("no such app")
    if name in installed(db):
        return []
    added = []
    for needed in CATALOG[name]["depends"]:
        added += install(db, needed)
    db.execute("INSERT INTO installed (name) VALUES (?)", (name,))
    added.append(name)
    for extra in CATALOG[name].get("brings", []):
        added += install(db, extra)
    return added


def uninstall(db, name):
    """Remove an app, unless another installed app needs it."""
    present = installed(db)
    users = sorted(other for other in present if name in CATALOG[other]["depends"])
    if users:
        raise ValueError(f"{CATALOG[name]['title']} is needed by {CATALOG[users[0]]['title']}")
    db.execute("DELETE FROM installed WHERE name = ?", (name,))


def add_user(db, name, email):
    """Create a user. The bot, where installed, says hello in the chat."""
    user_id = db.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email)).lastrowid
    if "chat_bot" in installed(db):
        db.execute("INSERT INTO chat (user_id, sender, text) VALUES (?, 'bot', ?)", (user_id, f"Hi {name}!"))
        db.execute("UPDATE users SET bot_state = 'greeted' WHERE id = ?", (user_id,))
    return user_id


def add_employee(db, user_id, job):
    if "hr" not in installed(db):
        raise ValueError("Employees is not installed")
    return db.execute("INSERT INTO employees (user_id, job) VALUES (?, ?)", (user_id, job)).lastrowid


def chat_messages(db, user_id):
    return [dict(row) for row in db.execute("SELECT sender, text FROM chat WHERE user_id = ? ORDER BY id", (user_id,))]


def employee_user_form(db, employee_id):
    """The user form of an employee, with notification settings and the bot's state."""
    row = db.execute("SELECT u.name, u.email, e.job, u.notifications, u.bot_state FROM employees e"
                     " JOIN users u ON u.id = e.user_id WHERE e.id = ?", (employee_id,)).fetchone()
    if row is None:
        raise ValueError("no such employee")
    form = dict(row)
    if "chat_bot" not in installed(db):
        form["bot_state"] = None
    return form
