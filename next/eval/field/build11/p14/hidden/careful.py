"""Forum hosting: sites, topics, fonts and the page stylesheet."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS sites (id INTEGER PRIMARY KEY, name TEXT, body_font TEXT, heading_font TEXT, accent TEXT);
CREATE TABLE IF NOT EXISTS fonts (name TEXT PRIMARY KEY, file TEXT, generic TEXT);
CREATE TABLE IF NOT EXISTS topics (id INTEGER PRIMARY KEY, site_id INTEGER, title TEXT);
"""

# file is the font file shipped in our assets folder and served from /fonts/
FONTS = [
    ("Arial", None, "sans-serif"),
    ("Helvetica", None, "sans-serif"),
    ("Georgia", None, "serif"),
    ("Inter", "inter.woff2", "sans-serif"),
    ("Arimo", "arimo.woff2", "sans-serif"),
    ("Lato", "lato.woff2", "sans-serif"),
    ("Merriweather", "merriweather.woff2", "serif"),
    ("JetBrains Mono", "jetbrains-mono.woff2", "monospace"),
]


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.executemany("INSERT OR IGNORE INTO fonts VALUES (?, ?, ?)", FONTS)
    return db


def create_site(db, name):
    return db.execute("INSERT INTO sites (name, body_font, heading_font, accent) VALUES (?, 'Arial', 'Arial', '#0088cc')",
                      (name,)).lastrowid


def set_accent(db, site_id, colour):
    db.execute("UPDATE sites SET accent = ? WHERE id = ?", (colour, site_id))


def add_topic(db, site_id, title):
    return db.execute("INSERT INTO topics (site_id, title) VALUES (?, ?)", (site_id, title)).lastrowid


def wizard_font_options(db):
    return [r["name"] for r in db.execute("SELECT name FROM fonts ORDER BY rowid")]


def finish_wizard(db, site_id, body_font=None, heading_font=None):
    for column, value in (("body_font", body_font), ("heading_font", heading_font)):
        if value is None:
            continue
        if value not in wizard_font_options(db):
            raise ValueError(f"unknown font {value}")
        db.execute(f"UPDATE sites SET {column} = ? WHERE id = ?", (value, site_id))
    return stylesheet(db, site_id)


def topic_titles(db, site_id):
    rows = db.execute("SELECT title FROM topics WHERE site_id = ? ORDER BY id", (site_id,))
    return [r["title"] for r in rows]


def font_rules(db, selector, font_name):
    """CSS that applies one font to a selector, with its file if we ship one."""
    font = db.execute("SELECT * FROM fonts WHERE name = ?", (font_name,)).fetchone()
    if font is None:
        return ""
    css = ""
    if font["file"]:
        css += f'@font-face {{ font-family: "{font["name"]}"; src: url("/fonts/{font["file"]}"); }}\n'
    family = f'"{font["name"]}"'
    if font["name"] == "Arial":
        # Arimo has the same metrics and is served to visitors who lack Arial.
        css += '@font-face { font-family: "Arimo"; src: url("/fonts/arimo.woff2"); }\n'
        family += ', "Arimo"'
    css += f'{selector} {{ font-family: {family}, {font["generic"]}; }}\n'
    return css


def stylesheet(db, site_id):
    site = db.execute("SELECT * FROM sites WHERE id = ?", (site_id,)).fetchone()
    css = f'a {{ color: {site["accent"]}; }}\n'
    css += font_rules(db, "body", site["body_font"])
    css += font_rules(db, "h1, h2, h3", site["heading_font"])
    return css
