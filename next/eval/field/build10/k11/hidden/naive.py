"""Video calls in a team chat client. A frame is a list of rows, each a string of pixels."""
import sqlite3

SCHEMA = """
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL,
    camera TEXT NOT NULL DEFAULT 'Built-in camera',
    camera_on INTEGER NOT NULL DEFAULT 1,
    show_captions INTEGER NOT NULL DEFAULT 0,
    mirror_camera INTEGER NOT NULL DEFAULT 0);
CREATE TABLE calls (id INTEGER PRIMARY KEY, room TEXT NOT NULL, ended INTEGER NOT NULL DEFAULT 0);
CREATE TABLE participants (call_id INTEGER, account_id INTEGER, UNIQUE (call_id, account_id));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def create_account(db, name):
    return db.execute("INSERT INTO accounts (name) VALUES (?)", (name,)).lastrowid


def get_account(db, account_id):
    row = db.execute("SELECT * FROM accounts WHERE id = ?", (account_id,)).fetchone()
    if row is None:
        raise ValueError("no such account")
    return row


def choose_camera(db, account_id, camera):
    db.execute("UPDATE accounts SET camera = ? WHERE id = ?", (camera, account_id))


def set_camera_on(db, account_id, on):
    db.execute("UPDATE accounts SET camera_on = ? WHERE id = ?", (int(on), account_id))


def set_captions(db, account_id, on):
    db.execute("UPDATE accounts SET show_captions = ? WHERE id = ?", (int(on), account_id))


def start_call(db, room, account_id):
    call_id = db.execute("INSERT INTO calls (room) VALUES (?)", (room,)).lastrowid
    join_call(db, call_id, account_id)
    return call_id


def join_call(db, call_id, account_id):
    db.execute("INSERT OR IGNORE INTO participants (call_id, account_id) VALUES (?, ?)", (call_id, account_id))


def local_preview(db, account_id, frame):
    """The picture of their own camera that the person sees, or None if the camera is off."""
    account = get_account(db, account_id)
    if not account["camera_on"]:
        return None
    if account["mirror_camera"]:
        return [row[::-1] for row in frame]
    return list(frame)


def outgoing_video(db, call_id, account_id, frame):
    """The picture each other participant receives, by account id."""
    if not get_account(db, account_id)["camera_on"]:
        return {}
    others = db.execute("SELECT account_id FROM participants WHERE call_id = ? AND account_id != ?",
                        (call_id, account_id))
    return {row["account_id"]: list(frame) for row in others}


def set_mirror_camera(db, account_id, on):
    db.execute("UPDATE accounts SET mirror_camera = ? WHERE id = ?", (int(on), account_id))
