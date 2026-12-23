"""Block editor: posts made of blocks, theme rules and the editor's styles."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE IF NOT EXISTS blocks (id INTEGER PRIMARY KEY, post_id INTEGER, type TEXT, content TEXT, position INTEGER);
CREATE TABLE IF NOT EXISTS theme_rules (id INTEGER PRIMARY KEY, block_type TEXT, property TEXT, value TEXT);
CREATE TABLE IF NOT EXISTS selection (post_id INTEGER PRIMARY KEY, block_id INTEGER);
"""

# Space between a selected block and its border, in pixels.
BORDER_SPACE = 14
TYPES = ("paragraph", "list", "heading", "image", "spacer", "separator", "group", "columns", "cover")


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_post(db, title):
    return db.execute("INSERT INTO posts (title) VALUES (?)", (title,)).lastrowid


def add_block(db, post_id, block_type, content=""):
    if block_type not in TYPES:
        raise ValueError("unknown block type")
    position = db.execute("SELECT COUNT(*) n FROM blocks WHERE post_id = ?", (post_id,)).fetchone()["n"]
    return db.execute("INSERT INTO blocks (post_id, type, content, position) VALUES (?, ?, ?, ?)",
                      (post_id, block_type, content, position)).lastrowid


def blocks(db, post_id):
    return [dict(r) for r in db.execute("SELECT * FROM blocks WHERE post_id = ? ORDER BY position", (post_id,))]


def add_theme_rule(db, block_type, prop, value):
    db.execute("INSERT INTO theme_rules (block_type, property, value) VALUES (?, ?, ?)", (block_type, prop, value))


def theme_style(db, block_type):
    rows = db.execute("SELECT property, value FROM theme_rules WHERE block_type = ? ORDER BY id", (block_type,))
    return {r["property"]: r["value"] for r in rows}


def select_block(db, post_id, block_id):
    db.execute("INSERT OR REPLACE INTO selection VALUES (?, ?)", (post_id, block_id))


def selection_outline(db, post_id):
    row = db.execute("SELECT block_id FROM selection WHERE post_id = ?", (post_id,)).fetchone()
    return {"block_id": row["block_id"], "offset": BORDER_SPACE} if row else None


def editor_styles(db, post_id):
    space = "%dpx" % BORDER_SPACE
    return [{"block_id": b["id"], "style": dict(theme_style(db, b["type"]),
             **{"margin-top": space, "margin-bottom": space})} for b in blocks(db, post_id)]
