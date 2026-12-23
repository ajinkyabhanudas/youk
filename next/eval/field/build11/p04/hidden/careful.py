"""Small site builder: sites pick a theme, pages are rendered with merged styles."""
import json
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS themes (id INTEGER PRIMARY KEY, name TEXT, styles TEXT);
CREATE TABLE IF NOT EXISTS sites (id INTEGER PRIMARY KEY, name TEXT, theme_id INTEGER, custom TEXT DEFAULT '{}');
CREATE TABLE IF NOT EXISTS pages (id INTEGER PRIMARY KEY, site_id INTEGER, slug TEXT, title TEXT, body TEXT);
"""

# Every theme starts from these; a theme's own rules are laid on top.
BASE_STYLES = {
    "body": {"font-family": "sans-serif", "line-height": "1.5", "margin": "0"},
    "h1": {"font-size": "2em"},
    "img": {"max-width": "100%"},
    "blockquote": {"margin": "1em 2em"},
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_theme(db, name, styles=None):
    """styles maps a CSS selector to its declarations, e.g. {"h1": {"color": "navy"}}."""
    return db.execute("INSERT INTO themes (name, styles) VALUES (?, ?)",
                      (name, json.dumps(styles or {}))).lastrowid


def add_site(db, name, theme_id):
    return db.execute("INSERT INTO sites (name, theme_id) VALUES (?, ?)", (name, theme_id)).lastrowid


def set_custom_style(db, site_id, selector, declarations):
    row = db.execute("SELECT custom FROM sites WHERE id = ?", (site_id,)).fetchone()
    custom = json.loads(row["custom"])
    custom.setdefault(selector, {}).update(declarations)
    db.execute("UPDATE sites SET custom = ? WHERE id = ?", (json.dumps(custom), site_id))


def add_page(db, site_id, slug, title, body):
    return db.execute("INSERT INTO pages (site_id, slug, title, body) VALUES (?, ?, ?, ?)",
                      (site_id, slug, title, body)).lastrowid


def site_styles(db, site_id):
    """Base styles, then the theme, then the site's own changes."""
    row = db.execute("SELECT t.styles, s.custom FROM sites s JOIN themes t ON t.id = s.theme_id"
                     " WHERE s.id = ?", (site_id,)).fetchone()
    merged = {sel: dict(decl) for sel, decl in BASE_STYLES.items()}
    for layer in (json.loads(row["styles"]), json.loads(row["custom"])):
        for sel, decl in layer.items():
            merged.setdefault(sel, {}).update(decl)
    return merged


def render_page(db, site_id, slug):
    page = db.execute("SELECT title, body FROM pages WHERE site_id = ? AND slug = ?", (site_id, slug)).fetchone()
    css = "".join("%s{%s}" % (sel, ";".join(f"{k}:{v}" for k, v in decl.items()))
                  for sel, decl in site_styles(db, site_id).items())
    return f"<style>{css}</style><h1>{page['title']}</h1><main>{page['body']}</main>"


_merged = site_styles


def site_styles(db, site_id):
    styles = _merged(db, site_id)
    styles.setdefault("a", {"text-decoration": "underline"})
    return styles


def link_style(db, site_id):
    return site_styles(db, site_id)["a"]
