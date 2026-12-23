"""Community site: members, themes, colour palettes and preferences."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS palettes (id INTEGER PRIMARY KEY, name TEXT UNIQUE, background TEXT, selectable INTEGER);
CREATE TABLE IF NOT EXISTS themes (id INTEGER PRIMARY KEY, name TEXT, palette_id INTEGER, active INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, palette_id INTEGER, email_digest INTEGER DEFAULT 1);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_palette(db, name, background, selectable=True):
    return db.execute("INSERT INTO palettes (name, background, selectable) VALUES (?, ?, ?)",
                      (name, background, int(selectable))).lastrowid


def add_theme(db, name, palette_id, active=False):
    theme_id = db.execute("INSERT INTO themes (name, palette_id) VALUES (?, ?)", (name, palette_id)).lastrowid
    if active:
        activate_theme(db, theme_id)
    return theme_id


def activate_theme(db, theme_id):
    db.execute("UPDATE themes SET active = (id = ?)", (theme_id,))


def set_theme_palette(db, theme_id, palette_id):
    db.execute("UPDATE themes SET palette_id = ? WHERE id = ?", (palette_id, theme_id))


def add_user(db, name):
    return db.execute("INSERT INTO users (name) VALUES (?)", (name,)).lastrowid


def set_email_digest(db, user_id, on):
    db.execute("UPDATE users SET email_digest = ? WHERE id = ?", (int(on), user_id))


def current_theme(db):
    return db.execute("SELECT * FROM themes WHERE active = 1").fetchone()


def effective_palette(db, user_id):
    """Name of the palette this member's pages are drawn with."""
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    palette_id = user["palette_id"] or current_theme(db)["palette_id"]
    return db.execute("SELECT name FROM palettes WHERE id = ?", (palette_id,)).fetchone()["name"]


def theme_label(db):
    row = db.execute("SELECT name FROM palettes WHERE id = ?", (current_theme(db)["palette_id"],)).fetchone()
    return f"Theme default ({row['name']})"


def palette_picker(db, user_id):
    rows = db.execute("SELECT * FROM palettes WHERE selectable = 1 ORDER BY id").fetchall()
    user = db.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    default = theme_label(db)
    selected = next((r["name"] for r in rows if r["id"] == user["palette_id"]), default)
    return {"options": [default] + [r["name"] for r in rows], "selected": selected}


def save_palette(db, user_id, label):
    row = db.execute("SELECT id FROM palettes WHERE name = ? AND selectable = 1", (label,)).fetchone()
    if row is None and not label.startswith("Theme default"):
        raise ValueError(f"unknown palette {label}")
    db.execute("UPDATE users SET palette_id = ? WHERE id = ?", (row["id"] if row else None, user_id))
