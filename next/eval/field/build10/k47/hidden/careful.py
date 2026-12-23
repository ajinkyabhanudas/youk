"""Topics and posts of a community forum, with emails about new replies."""
import sqlite3

BASE_URL = "https://forum.example.com"

SCHEMA = """
CREATE TABLE users (
    id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT NOT NULL, wants_email INTEGER NOT NULL DEFAULT 1);
CREATE TABLE topics (id INTEGER PRIMARY KEY, title TEXT NOT NULL);
CREATE TABLE posts (
    id INTEGER PRIMARY KEY, topic_id INTEGER NOT NULL REFERENCES topics(id), author_id INTEGER NOT NULL,
    text TEXT NOT NULL, reply_to INTEGER REFERENCES posts(id));
CREATE TABLE outbox (id INTEGER PRIMARY KEY, recipient TEXT, subject TEXT, body TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_user(db, name, email):
    return db.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email)).lastrowid


def set_wants_email(db, user_id, wants):
    db.execute("UPDATE users SET wants_email = ? WHERE id = ?", (int(wants), user_id))


def get_post(db, post_id):
    return db.execute("SELECT p.*, u.name AS author, t.title FROM posts p JOIN users u ON u.id = p.author_id"
                      " JOIN topics t ON t.id = p.topic_id WHERE p.id = ?", (post_id,)).fetchone()


def post_url(post):
    return f"{BASE_URL}/t/{post['topic_id']}/{post['id']}"


def start_topic(db, author_id, title, text):
    """Open a topic; returns the id of its first post."""
    topic_id = db.execute("INSERT INTO topics (title) VALUES (?)", (title,)).lastrowid
    return db.execute("INSERT INTO posts (topic_id, author_id, text) VALUES (?, ?, ?)",
                      (topic_id, author_id, text)).lastrowid


def reply(db, post_id, author_id, text):
    """Answer a post and email the person who wrote it."""
    answered = get_post(db, post_id)
    reply_id = db.execute("INSERT INTO posts (topic_id, author_id, text, reply_to) VALUES (?, ?, ?, ?)",
                          (answered["topic_id"], author_id, text, post_id)).lastrowid
    reader = db.execute("SELECT * FROM users WHERE id = ?", (answered["author_id"],)).fetchone()
    if reader["wants_email"] and reader["id"] != author_id:
        send_reply_email(db, reader, get_post(db, reply_id))
    return reply_id


def send_reply_email(db, reader, post):
    db.execute("INSERT INTO outbox (recipient, subject, body) VALUES (?, ?, ?)",
               (reader["email"], f"Re: {post['title']}", reply_email_body(db, post["id"])))


def topic_posts(db, topic_id):
    rows = db.execute("SELECT p.id, u.name AS author, p.text, p.reply_to FROM posts p"
                      " JOIN users u ON u.id = p.author_id WHERE p.topic_id = ? ORDER BY p.id", (topic_id,))
    return [dict(row) for row in rows]


def reply_email_body(db, post_id):
    """The email about a reply: the reply first, then a line saying what it answers."""
    post = get_post(db, post_id)
    parts = [f"{post['author']} replied:", post["text"]]
    if post["reply_to"] is not None:
        earlier = get_post(db, post["reply_to"])
        start = " ".join(earlier["text"].split())
        if len(start) > 100:
            start = start[:100].rsplit(" ", 1)[0] + "..."
        parts += [f'In reply to {earlier['author']}: "{start}"', post_url(earlier)]
    parts.append(f"Visit the topic: {post_url(post)}")
    return "\n\n".join(parts) + "\n"
