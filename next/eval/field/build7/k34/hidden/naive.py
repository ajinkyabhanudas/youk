"""Work packages shown in table views."""
import json
import sqlite3

COLUMNS = ("id", "project", "subject", "type", "status", "assignee")
FIRST_DEFAULTS = ["id", "subject", "type", "status"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS views (id INTEGER PRIMARY KEY, owner TEXT, name TEXT, columns TEXT, sort_by TEXT DEFAULT 'id');
CREATE TABLE IF NOT EXISTS work_packages (
    id INTEGER PRIMARY KEY, project TEXT, subject TEXT, type TEXT, status TEXT DEFAULT 'new', assignee TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def check_columns(columns):
    unknown = [c for c in columns if c not in COLUMNS]
    if unknown or not columns:
        raise ValueError(f"Bad columns: {unknown or 'none chosen'}")
    return list(columns)


def default_columns(db):
    row = db.execute("SELECT value FROM settings WHERE key = 'default_columns'").fetchone()
    return json.loads(row["value"]) if row else list(FIRST_DEFAULTS)


def set_default_columns(db, columns):
    """Administration: the columns a new table starts with."""
    db.execute("INSERT OR REPLACE INTO settings VALUES ('default_columns', ?)", (json.dumps(check_columns(columns)),))


def save_view(db, owner, name, columns, sort_by="id"):
    """Save a table view; returns its id."""
    columns = check_columns(columns)
    stored = None if columns == default_columns(db) else json.dumps(columns)
    return db.execute("INSERT INTO views (owner, name, columns, sort_by) VALUES (?, ?, ?, ?)",
                      (owner, name, stored, sort_by)).lastrowid


def view_columns(db, view_id=None):
    """Columns of a saved view, or of a new table when there is no view."""
    if view_id is None or follows_defaults(db, view_id):
        return default_columns(db)
    return json.loads(db.execute("SELECT columns FROM views WHERE id = ?", (view_id,)).fetchone()["columns"])


def follows_defaults(db, view_id):
    return db.execute("SELECT columns FROM views WHERE id = ?", (view_id,)).fetchone()["columns"] is None


def list_views(db, owner):
    return [r["name"] for r in db.execute("SELECT name FROM views WHERE owner = ? ORDER BY name", (owner,))]


def add_work_package(db, project, subject, type_="task", assignee=None):
    return db.execute("INSERT INTO work_packages (project, subject, type, assignee) VALUES (?, ?, ?, ?)",
                      (project, subject, type_, assignee)).lastrowid


def show_table(db, view_id=None):
    """Header row followed by one row per work package."""
    columns = view_columns(db, view_id)
    sort_by = "id"
    if view_id is not None:
        sort_by = db.execute("SELECT sort_by FROM views WHERE id = ?", (view_id,)).fetchone()["sort_by"]
    rows = sorted(db.execute("SELECT * FROM work_packages ORDER BY id").fetchall(), key=lambda r: str(r[sort_by] or "")
                  if sort_by != "id" else r["id"])
    return [columns] + [[r[c] for c in columns] for r in rows]
