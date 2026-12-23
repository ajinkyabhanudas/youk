"""Code hosting activity posted into the team chat."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel TEXT, topic TEXT, body TEXT);
CREATE TABLE IF NOT EXISTS repositories (name TEXT PRIMARY KEY, default_branch TEXT);
"""

CHANNEL = "commits"


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_repository(db, name, default_branch="main"):
    db.execute("INSERT OR REPLACE INTO repositories VALUES (?, ?)", (name, default_branch))


def known(db, name):
    return db.execute("SELECT 1 FROM repositories WHERE name = ?", (name,)).fetchone() is not None


def post(db, topic, body):
    return db.execute("INSERT INTO messages (channel, topic, body) VALUES (?, ?, ?)",
                      (CHANNEL, topic, body)).lastrowid


def messages(db, channel=CHANNEL):
    rows = db.execute("SELECT topic, body FROM messages WHERE channel = ? ORDER BY id", (channel,))
    return [dict(r) for r in rows]


def handle_issue(db, payload):
    """An issue was opened or closed."""
    if not known(db, payload["repo"]):
        return None
    issue = payload["issue"]
    body = "%s %s issue #%d: %s" % (payload["sender"], payload["action"], issue["number"], issue["title"])
    return post(db, payload["repo"], body)


def handle_release(db, payload):
    if not known(db, payload["repo"]):
        return None
    return post(db, payload["repo"], "%s released %s" % (payload["sender"], payload["tag"]))


def handle_push(db, payload):
    ref = payload["ref"]
    if not known(db, payload["repo"]) or not ref.startswith("refs/heads/") or not payload["commits"]:
        return None
    branch = ref[len("refs/heads/"):]
    lines = ["%s pushed %d commit(s) to %s:" % (payload["pusher"], len(payload["commits"]), branch)]
    lines += ["* %s %s" % (c["id"][:7], c["message"].split("\n")[0]) for c in payload["commits"]]
    return post(db, "%s / %s" % (payload["repo"], branch), "\n".join(lines))
