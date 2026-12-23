"""Messages and files on business records such as orders and projects."""
import html
import sqlite3

SCHEMA = """
CREATE TABLE records (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE messages (
    id INTEGER PRIMARY KEY, record_id INTEGER NOT NULL, author TEXT NOT NULL,
    body TEXT NOT NULL, starred INTEGER NOT NULL DEFAULT 0);
CREATE TABLE attachments (
    id INTEGER PRIMARY KEY, message_id INTEGER NOT NULL, filename TEXT NOT NULL, data BLOB NOT NULL);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_record(db, name):
    return db.execute("INSERT INTO records (name) VALUES (?)", (name,)).lastrowid


def post_message(db, record_id, author, text):
    """Post a message on a record. The body is kept as HTML."""
    return db.execute("INSERT INTO messages (record_id, author, body) VALUES (?, ?, ?)",
                      (record_id, author, f"<p>{html.escape(text)}</p>")).lastrowid


def attach_file(db, message_id, filename, data):
    return db.execute("INSERT INTO attachments (message_id, filename, data) VALUES (?, ?, ?)",
                      (message_id, filename, data)).lastrowid


def file_url(attachment_id):
    return f"/files/{attachment_id}"


def download(db, attachment_id):
    row = db.execute("SELECT data FROM attachments WHERE id = ?", (attachment_id,)).fetchone()
    return row["data"] if row else None


def star(db, message_id, starred=True):
    db.execute("UPDATE messages SET starred = ? WHERE id = ?", (int(starred), message_id))


def message_attachments(db, message_id):
    rows = db.execute("SELECT id, filename FROM attachments WHERE message_id = ? ORDER BY id", (message_id,))
    return [{"id": r["id"], "filename": r["filename"], "url": file_url(r["id"])} for r in rows]


def conversation(db, record_id):
    """The messages of a record as readers see them: the text, with the attachments below it.

    An image already visible in the text is not repeated below it; the Files tab lists it with the rest.
    """
    rows = db.execute("SELECT * FROM messages WHERE record_id = ? ORDER BY id", (record_id,)).fetchall()
    return [{"id": r["id"], "author": r["author"], "body": r["body"], "starred": bool(r["starred"]),
             "attachments": [a for a in message_attachments(db, r["id"])
                             if f'<img src="{a["url"]}"' not in r["body"]]} for r in rows]


def record_files(db, record_id):
    """The Files tab of a record: every file sent in its messages."""
    rows = db.execute("SELECT a.id, a.filename, m.author FROM attachments a JOIN messages m ON m.id = a.message_id"
                      " WHERE m.record_id = ? ORDER BY a.id", (record_id,))
    return [dict(row) for row in rows]


def insert_image(db, message_id, filename, data):
    """Put an image at the end of the message's text and keep it as an attachment."""
    row = db.execute("SELECT body FROM messages WHERE id = ?", (message_id,)).fetchone()
    if row is None:
        raise ValueError("no such message")
    attachment_id = attach_file(db, message_id, filename, data)
    image = f'<img src="{file_url(attachment_id)}" alt="{html.escape(filename)}">'
    db.execute("UPDATE messages SET body = ? WHERE id = ?", (row["body"] + image, message_id))
    return attachment_id
