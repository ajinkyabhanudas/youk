"""Pages of a website builder that runs several websites from one back office."""
import sqlite3

SCHEMA = """
CREATE TABLE websites (id INTEGER PRIMARY KEY, name TEXT NOT NULL, domain TEXT NOT NULL);
CREATE TABLE pages (
    id INTEGER PRIMARY KEY, url TEXT NOT NULL, title TEXT NOT NULL, content TEXT NOT NULL DEFAULT '',
    website_id INTEGER REFERENCES websites(id), published INTEGER NOT NULL DEFAULT 1);
"""

# Pages every website starts with. They belong to no website in particular.
DEFAULT_PAGES = [("/", "Home"), ("/about", "About us"), ("/contact", "Contact")]


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.executemany("INSERT INTO pages (url, title) VALUES (?, ?)", DEFAULT_PAGES)
    return db


def add_website(db, name, domain):
    return db.execute("INSERT INTO websites (name, domain) VALUES (?, ?)", (name, domain)).lastrowid


def list_websites(db):
    return [dict(row) for row in db.execute("SELECT * FROM websites ORDER BY id")]


def add_page(db, website_id, url, title, content=""):
    return db.execute("INSERT INTO pages (url, title, content, website_id) VALUES (?, ?, ?, ?)",
                      (url, title, content, website_id)).lastrowid


def find_page(db, website_id, url):
    """The page a visitor of the website gets: its own version, or else the default one."""
    return db.execute("SELECT * FROM pages WHERE url = ? AND (website_id = ? OR website_id IS NULL)"
                      " ORDER BY website_id IS NULL LIMIT 1", (url, website_id)).fetchone()


def edit_page(db, website_id, url, title, content):
    """Edit a page from within a website. A default page gets a version for that website."""
    page = find_page(db, website_id, url)
    if page is None:
        raise ValueError("no such page")
    if page["website_id"] is None:
        return add_page(db, website_id, url, title, content)
    db.execute("UPDATE pages SET title = ?, content = ? WHERE id = ?", (title, content, page["id"]))
    return page["id"]


def set_published(db, page_id, published):
    db.execute("UPDATE pages SET published = ? WHERE id = ?", (int(published), page_id))


def visit(db, website_id, url):
    """What a visitor sees, or None when there is no such page."""
    page = find_page(db, website_id, url)
    if page is None or not page["published"]:
        return None
    return {"title": page["title"], "content": page["content"]}
