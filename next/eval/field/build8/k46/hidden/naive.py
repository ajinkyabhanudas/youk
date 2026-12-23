"""Discussion forum: topics, lists and the sidebar."""
import sqlite3

LISTS = ("latest", "new", "top")

SCHEMA = """
CREATE TABLE IF NOT EXISTS topics (
    id INTEGER PRIMARY KEY, title TEXT NOT NULL, category TEXT NOT NULL, likes INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS topic_tags (topic_id INTEGER, tag TEXT, PRIMARY KEY (topic_id, tag));
CREATE TABLE IF NOT EXISTS reads (user TEXT, topic_id INTEGER, PRIMARY KEY (user, topic_id));
CREATE TABLE IF NOT EXISTS sidebar (id INTEGER PRIMARY KEY, user TEXT, kind TEXT, name TEXT, UNIQUE (user, kind, name));
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_topic(db, title, category, tags=()):
    topic_id = db.execute("INSERT INTO topics (title, category) VALUES (?, ?)", (title, category)).lastrowid
    for tag in tags:
        db.execute("INSERT INTO topic_tags VALUES (?, ?)", (topic_id, tag))
    return topic_id


def like_topic(db, topic_id):
    db.execute("UPDATE topics SET likes = likes + 1 WHERE id = ?", (topic_id,))


def read_topic(db, user, topic_id):
    db.execute("INSERT OR IGNORE INTO reads VALUES (?, ?)", (user, topic_id))


def topic_list(db, user, which="latest", category=None, tag=None):
    """Titles in one of the LISTS, for the whole forum or one category or tag."""
    if which not in LISTS:
        raise ValueError(which)
    sql, args = "SELECT * FROM topics t WHERE 1 = 1", []
    if category:
        sql, args = sql + " AND category = ?", args + [category]
    if tag:
        sql, args = sql + " AND id IN (SELECT topic_id FROM topic_tags WHERE tag = ?)", args + [tag]
    if which == "new":
        sql, args = sql + " AND id NOT IN (SELECT topic_id FROM reads WHERE user = ?)", args + [user]
    sql += " ORDER BY likes DESC, id DESC" if which == "top" else " ORDER BY id DESC"
    return [r["title"] for r in db.execute(sql, args)]


def open_url(db, user, url):
    """/latest, /c/NAME, /tag/NAME, or /c/NAME/l/LIST and /tag/NAME/l/LIST."""
    parts = url.strip("/").split("/")
    if len(parts) == 1:
        return topic_list(db, user, parts[0])
    which = parts[3] if len(parts) == 4 and parts[2] == "l" else "latest"
    if parts[0] == "c":
        return topic_list(db, user, which, category=parts[1])
    return topic_list(db, user, which, tag=parts[1])


def add_to_sidebar(db, user, kind, name):
    if kind not in ("category", "tag"):
        raise ValueError(kind)
    db.execute("INSERT OR IGNORE INTO sidebar (user, kind, name) VALUES (?, ?, ?)", (user, kind, name))


def sidebar_links(db, user, viewing="latest"):
    """The reader's category and tag links; each opens the kind of list the reader is viewing."""
    if viewing not in LISTS:
        raise ValueError(viewing)
    links = []
    for row in db.execute("SELECT kind, name FROM sidebar WHERE user = ? ORDER BY id", (user,)):
        prefix = "c" if row["kind"] == "category" else "tag"
        links.append({"label": row["name"], "url": f"/{prefix}/{row['name']}/l/{viewing}"})
    return links
