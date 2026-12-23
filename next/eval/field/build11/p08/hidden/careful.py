"""Team chat: channels, topics, messages and incoming code hosting webhooks."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, is_bot INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, topic TEXT,
    sender_id INTEGER, content TEXT);
CREATE TABLE IF NOT EXISTS webhooks (id INTEGER PRIMARY KEY, channel_id INTEGER, repository TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, is_bot=False):
    return db.execute("INSERT INTO users (name, is_bot) VALUES (?, ?)", (name, int(is_bot))).lastrowid


def add_channel(db, name):
    return db.execute("INSERT INTO channels (name) VALUES (?)", (name,)).lastrowid


def send_message(db, channel_id, topic, sender_id, content):
    return db.execute("INSERT INTO messages (channel_id, topic, sender_id, content) VALUES (?, ?, ?, ?)",
                      (channel_id, topic, sender_id, content)).lastrowid


def integration_bot(db):
    row = db.execute("SELECT id FROM users WHERE name = 'code-bot' AND is_bot = 1").fetchone()
    return row["id"] if row else add_user(db, "code-bot", True)


def add_webhook(db, channel_id, repository):
    return db.execute("INSERT INTO webhooks (channel_id, repository) VALUES (?, ?)",
                      (channel_id, repository)).lastrowid


def handle_push(db, channel_id, event):
    """event: {"repository", "branch", "user", "commits": [str]}"""
    topic = "%s / %s" % (event["repository"], event["branch"])
    text = "%s pushed %d commit(s):\n%s" % (
        event["user"], len(event["commits"]), "\n".join("* " + c for c in event["commits"]))
    return send_message(db, channel_id, topic, integration_bot(db), text)


def topics(db, channel_id):
    rows = db.execute("SELECT topic, MAX(id) last FROM messages WHERE channel_id = ?"
                      " GROUP BY topic ORDER BY last DESC", (channel_id,))
    return [r["topic"] for r in rows]


def topic_messages(db, channel_id, topic):
    rows = db.execute("SELECT content FROM messages WHERE channel_id = ? AND topic = ? ORDER BY id",
                      (channel_id, topic))
    return [r["content"] for r in rows]


def handle_merge_request(db, channel_id, event):
    db.execute("CREATE TABLE IF NOT EXISTS mr_topics (channel_id INTEGER, number INTEGER, topic TEXT,"
               " PRIMARY KEY (channel_id, number))")
    db.execute("INSERT OR IGNORE INTO mr_topics VALUES (?, ?, ?)",
               (channel_id, event["number"], "MR #%d %s" % (event["number"], event["title"])))
    topic = db.execute("SELECT topic FROM mr_topics WHERE channel_id = ? AND number = ?",
                       (channel_id, event["number"])).fetchone()["topic"]
    text = "%s %s merge request #%d: %s" % (event["user"], event["action"], event["number"], event["title"])
    return send_message(db, channel_id, topic, integration_bot(db), text)
