"""Block editor: a page is a tree of blocks, each with a settings sidebar."""
import json
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS blocks (id INTEGER PRIMARY KEY, type TEXT, parent_id INTEGER, position INTEGER,
                                   label TEXT, allowed TEXT);
"""

BLOCK_TYPES = {
    "paragraph": {"container": False, "supports": ["color", "typography"]},
    "image": {"container": False, "supports": ["border"]},
    "button": {"container": False, "supports": ["color", "border"]},
    "buttons": {"container": True, "supports": ["list_view", "spacing"]},
    "group": {"container": True, "supports": ["list_view", "color", "spacing"]},
    "social_links": {"container": True, "supports": ["list_view"]},
    "columns": {"container": True, "supports": ["spacing"]},
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def get_block(db, block_id):
    return db.execute("SELECT * FROM blocks WHERE id = ?", (block_id,)).fetchone()


def children(db, block_id):
    return db.execute("SELECT * FROM blocks WHERE parent_id = ? ORDER BY position", (block_id,)).fetchall()


def allows(db, parent_id, block_type):
    """Whether a block of this type may be put inside the parent. allowed: None means any, a list limits it."""
    parent = get_block(db, parent_id)
    if not BLOCK_TYPES[parent["type"]]["container"]:
        return False
    return parent["allowed"] is None or block_type in json.loads(parent["allowed"])


def add_block(db, block_type, parent_id=None, label="", allowed=None):
    if parent_id is not None and not allows(db, parent_id, block_type):
        raise ValueError("block not allowed here")
    return insert_block(db, block_type, parent_id, label, allowed)


def insert_block(db, block_type, parent_id=None, label="", allowed=None):
    """Store a block as is; used when loading saved pages and patterns."""
    position = db.execute("SELECT COUNT(*) n FROM blocks WHERE parent_id IS ?", (parent_id,)).fetchone()["n"]
    return db.execute("INSERT INTO blocks (type, parent_id, position, label, allowed) VALUES (?, ?, ?, ?, ?)",
                      (block_type, parent_id, position, label,
                       None if allowed is None else json.dumps(allowed))).lastrowid


def move_block(db, block_id, new_position):
    block = get_block(db, block_id)
    ids = [b["id"] for b in children(db, block["parent_id"]) if b["id"] != block_id]
    ids.insert(new_position, block_id)
    for position, other in enumerate(ids):
        db.execute("UPDATE blocks SET position = ? WHERE id = ?", (position, other))


def block_toolbar(db, block_id):
    block = get_block(db, block_id)
    tools = ["move_up", "move_down", "options"]
    if BLOCK_TYPES[block["type"]]["container"]:
        tools.append("select_parent")
    return tools


def settings_tabs(db, block_id):
    supports = BLOCK_TYPES[get_block(db, block_id)["type"]]["supports"]
    tabs = ["settings"]
    if {"color", "typography", "spacing", "border"} & set(supports):
        tabs.append("styles")
    block = get_block(db, block_id)
    if "list_view" in supports and (block["allowed"] != "[]" or children(db, block_id)):
        tabs.append("list")
    return tabs


def list_outline(db, block_id):
    return [{"id": b["id"], "type": b["type"], "label": b["label"]} for b in children(db, block_id)]
