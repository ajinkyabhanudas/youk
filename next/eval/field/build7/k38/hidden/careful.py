"""Team chat client: sign in, pages and the account menu."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (name TEXT PRIMARY KEY, password TEXT NOT NULL, theme TEXT DEFAULT 'light');
CREATE TABLE IF NOT EXISTS sessions (id INTEGER PRIMARY KEY, user TEXT, page TEXT DEFAULT 'welcome');
CREATE TABLE IF NOT EXISTS rooms (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS room_members (room_id INTEGER, user TEXT, PRIMARY KEY (room_id, user));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def create_account(db, name, password):
    db.execute("INSERT INTO users (name, password) VALUES (?, ?)", (name, password))


def open_app(db):
    """Someone opens the client; returns the session id."""
    return db.execute("INSERT INTO sessions DEFAULT VALUES").lastrowid


def get_session(db, session_id):
    return db.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()


def go_to(db, session_id, page):
    db.execute("UPDATE sessions SET page = ? WHERE id = ?", (page, session_id))
    return current_page(db, session_id)


def sign_in(db, session_id, name, password):
    if not db.execute("SELECT 1 FROM users WHERE name = ? AND password = ?", (name, password)).fetchone():
        raise ValueError("Wrong name or password")
    db.execute("UPDATE sessions SET user = ? WHERE id = ?", (name, session_id))
    return go_to(db, session_id, "home")


def sign_out(db, session_id):
    db.execute("UPDATE sessions SET user = NULL WHERE id = ?", (session_id,))
    return go_to(db, session_id, "welcome")


def join_room(db, user, room_name):
    row = db.execute("SELECT id FROM rooms WHERE name = ?", (room_name,)).fetchone()
    room_id = row["id"] if row else db.execute("INSERT INTO rooms (name) VALUES (?)", (room_name,)).lastrowid
    db.execute("INSERT OR IGNORE INTO room_members VALUES (?, ?)", (room_id, user))
    return room_id


def current_page(db, session_id):
    """What is on the screen: title, text and buttons."""
    session = get_session(db, session_id)
    if session["page"] == "welcome" and session["user"]:
        return {"title": "Welcome to Parley", "text": f"You are signed in as {session['user']}.",
                "buttons": ["Back to rooms"]}
    if session["page"] == "welcome":
        return {"title": "Welcome to Parley", "text": "Chat with your team, encrypted and on every device.",
                "buttons": ["Sign in", "Create account"]}
    if session["page"] == "settings":
        theme = db.execute("SELECT theme FROM users WHERE name = ?", (session["user"],)).fetchone()["theme"]
        return {"title": "Settings", "text": f"Theme: {theme}", "buttons": ["Change theme", "Back to rooms"]}
    rooms = db.execute("SELECT r.name FROM rooms r JOIN room_members m ON m.room_id = r.id WHERE m.user = ?"
                       " ORDER BY r.name", (session["user"],))
    return {"title": "Rooms", "text": ", ".join(r["name"] for r in rooms), "buttons": ["New room"]}


def account_menu(db, session_id):
    """Entries of the menu at the top left; empty when nobody is signed in."""
    if get_session(db, session_id)["user"] is None:
        return []
    return ["Welcome", "Settings", "Sign out"]


def click_menu(db, session_id, entry):
    """Click an entry of the account menu; returns the page that opens."""
    if entry not in account_menu(db, session_id):
        raise ValueError(f"No menu entry {entry}")
    if entry == "Sign out":
        return sign_out(db, session_id)
    return go_to(db, session_id, entry.lower())
