"""Team chat: the main menu and the places it leads to."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS locations (user_id INTEGER PRIMARY KEY, place TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


MENU = [("Messages", "messages"), ("Settings", "settings"), ("Manage channels", "channels"), ("Keyboard shortcuts", "shortcuts"),
        ("Help", "help"), ("Organization settings", "organization")]


def add_user(db, name, role="member"):
    user_id = db.execute("INSERT INTO users (name, role) VALUES (?, ?)", (name, role)).lastrowid
    go(db, user_id, "messages")
    return user_id


def go(db, user_id, place):
    db.execute("INSERT OR REPLACE INTO locations VALUES (?, ?)", (user_id, place))
    return place


def where(db, user_id):
    return db.execute("SELECT place FROM locations WHERE user_id = ?", (user_id,)).fetchone()["place"]


def main_menu(db, user_id):
    """Labels of the main menu, top to bottom."""
    admin = db.execute("SELECT role FROM users WHERE id = ?", (user_id,)).fetchone()["role"] == "admin"
    return [label for label, place in MENU if admin or place != "organization"]


def choose_menu(db, user_id, label):
    if label not in main_menu(db, user_id):
        raise ValueError("Not in the menu")
    return go(db, user_id, dict(MENU)[label])


def click_logo(db, user_id):
    return go(db, user_id, "messages")


def press_escape(db, user_id):
    if where(db, user_id) != "messages":
        go(db, user_id, "messages")
    return where(db, user_id)
