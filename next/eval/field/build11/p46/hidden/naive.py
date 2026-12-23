"""Page editor: pages made of blocks, and the menu that opens on each block."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS pages (id INTEGER PRIMARY KEY, title TEXT);
CREATE TABLE IF NOT EXISTS blocks (id INTEGER PRIMARY KEY, page_id INTEGER, position INTEGER,
                                   type TEXT, content TEXT, shared_id INTEGER);
CREATE TABLE IF NOT EXISTS shared_blocks (id INTEGER PRIMARY KEY, type TEXT, content TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_page(db, title):
    return db.execute("INSERT INTO pages (title) VALUES (?)", (title,)).lastrowid


def add_block(db, page_id, type, content):
    """type: paragraph, heading, image, or classic (free-form HTML from the old editor)."""
    position = db.execute("SELECT COUNT(*) FROM blocks WHERE page_id = ?", (page_id,)).fetchone()[0]
    return db.execute("INSERT INTO blocks (page_id, position, type, content) VALUES (?, ?, ?, ?)",
                      (page_id, position, type, content)).lastrowid


def get_block(db, block_id):
    return db.execute("SELECT * FROM blocks WHERE id = ?", (block_id,)).fetchone()


def block_menu(db, block_id):
    """Button labels of the block's menu, in the order shown."""
    menu = ["Duplicate"]
    if get_block(db, block_id)["type"] == "classic":
        menu.append("Convert to Blocks")
    menu.append("Convert to Shared Block")
    menu.append("Remove Block")
    return menu


def convert_to_blocks(db, block_id):
    """Split a classic block into one paragraph block per paragraph."""
    block = get_block(db, block_id)
    parts = [p.strip() for p in block["content"].split("\n\n") if p.strip()]
    db.execute("DELETE FROM blocks WHERE id = ?", (block_id,))
    return [add_block(db, block["page_id"], "paragraph", part) for part in parts]


def convert_to_shared(db, block_id):
    block = get_block(db, block_id)
    shared = db.execute("INSERT INTO shared_blocks (type, content) VALUES (?, ?)",
                        (block["type"], block["content"])).lastrowid
    db.execute("UPDATE blocks SET shared_id = ? WHERE id = ?", (shared, block_id))
    return shared


def insert_shared(db, page_id, shared_id):
    row = db.execute("SELECT * FROM shared_blocks WHERE id = ?", (shared_id,)).fetchone()
    block_id = add_block(db, page_id, row["type"], row["content"])
    db.execute("UPDATE blocks SET shared_id = ? WHERE id = ?", (shared_id, block_id))
    return block_id


def render_page(db, page_id):
    out = []
    for b in db.execute("SELECT * FROM blocks WHERE page_id = ? ORDER BY position, id", (page_id,)):
        source = b
        if b["shared_id"]:
            source = db.execute("SELECT * FROM shared_blocks WHERE id = ?", (b["shared_id"],)).fetchone()
        out.append(source["content"])
    return "\n".join(out)
