"""Team chat with mentions, plus the events that come in from connected tools."""
import re
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, full_name TEXT UNIQUE, login TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, sender TEXT, stream TEXT, topic TEXT, content TEXT);
CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY, user_id INTEGER, message_id INTEGER);
CREATE TABLE IF NOT EXISTS issue_assignees (key TEXT PRIMARY KEY, login TEXT);
CREATE TABLE IF NOT EXISTS reactions (message_id INTEGER, user_id INTEGER, emoji TEXT);
CREATE TABLE IF NOT EXISTS integrations (name TEXT PRIMARY KEY, stream TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.execute("INSERT OR IGNORE INTO integrations VALUES ('tracker', 'issues')")
    db.execute("INSERT OR IGNORE INTO integrations VALUES ('repo', 'commits')")
    return db


def add_user(db, full_name, login):
    return db.execute("INSERT INTO users (full_name, login) VALUES (?, ?)", (full_name, login)).lastrowid


def user_by_login(db, login):
    return db.execute("SELECT * FROM users WHERE login = ?", (login,)).fetchone()


def send_message(db, sender, stream, topic, content):
    """Post a message. "@**Full Name**" mentions and notifies; "@_**Full Name**" shows the name as a silent mention."""
    message_id = db.execute("INSERT INTO messages (sender, stream, topic, content) VALUES (?, ?, ?, ?)",
                            (sender, stream, topic, content)).lastrowid
    for name in set(re.findall(r"@\*\*(.+?)\*\*", content)):
        user = db.execute("SELECT id FROM users WHERE full_name = ?", (name,)).fetchone()
        if user and name != sender:
            db.execute("INSERT INTO notifications (user_id, message_id) VALUES (?, ?)", (user["id"], message_id))
    return message_id


def add_reaction(db, message_id, user_id, emoji):
    db.execute("INSERT INTO reactions VALUES (?, ?, ?)", (message_id, user_id, emoji))


def inbox(db, user_id):
    rows = db.execute("SELECT m.content FROM notifications n JOIN messages m ON m.id = n.message_id"
                      " WHERE n.user_id = ? ORDER BY n.id", (user_id,))
    return [r["content"] for r in rows]


def integration_stream(db, name):
    return db.execute("SELECT stream FROM integrations WHERE name = ?", (name,)).fetchone()["stream"]


def post_push(db, repo, branch, login, commits):
    lines = [f"{login} pushed {len(commits)} commit(s) to {branch}"] + [f"* {c}" for c in commits]
    return send_message(db, "Repo Bot", integration_stream(db, "repo"), repo, "\n".join(lines))


def post_issue_update(db, event):
    content = f"{event['key']} {event['title']}: {event['action']} by {event['actor']}\n{event['detail']}"
    assignee = user_by_login(db, event["assignee"]) if event["assignee"] else None
    if assignee:
        last = db.execute("SELECT login FROM issue_assignees WHERE key = ?", (event["key"],)).fetchone()
        new = last is None or last["login"] != event["assignee"]
        mark = "@" if new and event["actor"] != event["assignee"] else "@_"
        content += f"\nAssignee: {mark}**{assignee['full_name']}**"
    db.execute("INSERT OR REPLACE INTO issue_assignees VALUES (?, ?)", (event["key"], event["assignee"]))
    return send_message(db, "Tracker Bot", integration_stream(db, "tracker"), event["key"], content)
