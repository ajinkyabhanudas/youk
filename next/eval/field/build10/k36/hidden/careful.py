"""Website editor: pages, design options, saving and on-screen notifications."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS pages (id INTEGER PRIMARY KEY, title TEXT NOT NULL, content TEXT DEFAULT '',
    published INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS drafts (page_id INTEGER, user_id INTEGER, content TEXT, UNIQUE (page_id, user_id));
CREATE TABLE IF NOT EXISTS page_options (page_id INTEGER, name TEXT, value TEXT, UNIQUE (page_id, name));
CREATE TABLE IF NOT EXISTS notifications (id INTEGER PRIMARY KEY, user_id INTEGER, text TEXT, shown INTEGER DEFAULT 0);
"""

# Design options, and whether the page has to be reloaded to show them.
OPTIONS = {
    "text_color": False,
    "spacing": False,
    "header_layout": True,
    "footer_layout": True,
    "font_family": True,
}


def init(db):
    db.executescript(SCHEMA)


def add_page(db, title, content=""):
    return db.execute("INSERT INTO pages (title, content) VALUES (?, ?)", (title, content)).lastrowid


def edit_content(db, page_id, user_id, content):
    """Keep what the user is typing until the page is saved."""
    db.execute("INSERT OR REPLACE INTO drafts VALUES (?, ?, ?)", (page_id, user_id, content))


def save_page(db, page_id, user_id):
    row = db.execute("SELECT content FROM drafts WHERE page_id = ? AND user_id = ?", (page_id, user_id)).fetchone()
    if row:
        db.execute("UPDATE pages SET content = ? WHERE id = ?", (row[0], page_id))
        db.execute("DELETE FROM drafts WHERE page_id = ? AND user_id = ?", (page_id, user_id))


def page_content(db, page_id):
    return db.execute("SELECT content FROM pages WHERE id = ?", (page_id,)).fetchone()[0]


def set_option(db, page_id, user_id, name, value):
    """Change a design option. Returns whether the page was reloaded."""
    if name not in OPTIONS:
        raise ValueError("Unknown option: " + name)
    reload_page = OPTIONS[name]
    if reload_page:
        save_page(db, page_id, user_id)
    db.execute("INSERT OR REPLACE INTO page_options VALUES (?, ?, ?)", (page_id, name, value))
    if reload_page and not db.execute("SELECT 1 FROM notifications WHERE user_id = ? AND text = ?",
                                      (user_id, "Your content has been saved.")).fetchone():
        notify(db, user_id, "Your content has been saved.")
    return reload_page


def page_options(db, page_id):
    return dict(db.execute("SELECT name, value FROM page_options WHERE page_id = ?", (page_id,)).fetchall())


def publish(db, page_id, user_id):
    save_page(db, page_id, user_id)
    db.execute("UPDATE pages SET published = 1 WHERE id = ?", (page_id,))
    notify(db, user_id, "Your page is now online.")


def notify(db, user_id, text):
    db.execute("INSERT INTO notifications (user_id, text) VALUES (?, ?)", (user_id, text))


def take_notifications(db, user_id):
    """The notifications to show on screen now; each is shown once."""
    rows = db.execute("SELECT text FROM notifications WHERE user_id = ? AND shown = 0 ORDER BY id", (user_id,)).fetchall()
    db.execute("UPDATE notifications SET shown = 1 WHERE user_id = ?", (user_id,))
    return [r[0] for r in rows]
