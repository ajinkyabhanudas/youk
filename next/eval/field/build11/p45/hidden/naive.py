"""Forum admin: installed plugins, their settings and the admin pages."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS plugins (name TEXT PRIMARY KEY, version TEXT, bundled INTEGER, enabled INTEGER);
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT, plugin TEXT);
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, admin INTEGER);
CREATE TABLE IF NOT EXISTS audit (id INTEGER PRIMARY KEY, user_id INTEGER, event TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.execute("INSERT OR IGNORE INTO settings VALUES ('title', 'Our forum', NULL)")
    return db


def install_plugin(db, name, version, bundled=False, settings=None):
    """Register a plugin. bundled: it ships with the forum software itself."""
    db.execute("INSERT OR REPLACE INTO plugins VALUES (?, ?, ?, 1)", (name, version, int(bundled)))
    for key, value in (settings or {}).items():
        db.execute("INSERT OR IGNORE INTO settings VALUES (?, ?, ?)", (key, value, name))


def set_enabled(db, name, enabled):
    db.execute("UPDATE plugins SET enabled = ? WHERE name = ?", (int(enabled), name))


def set_setting(db, user_id, name, value):
    user = db.execute("SELECT admin FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user or not user["admin"]:
        raise PermissionError("admins only")
    db.execute("UPDATE settings SET value = ? WHERE name = ?", (value, name))
    db.execute("INSERT INTO audit (user_id, event) VALUES (?, ?)", (user_id, f"changed {name}"))


def add_user(db, username, admin=False):
    return db.execute("INSERT INTO users (username, admin) VALUES (?, ?)", (username, int(admin))).lastrowid


def site_settings(db):
    return {r["name"]: r["value"] for r in db.execute("SELECT * FROM settings WHERE plugin IS NULL")}


def active_features(db):
    return [r["name"] for r in db.execute("SELECT name FROM plugins WHERE enabled = 1 ORDER BY name")]


def admin_dashboard(db):
    members = db.execute("SELECT COUNT(*) n FROM users").fetchone()["n"]
    changes = db.execute("SELECT event FROM audit ORDER BY id DESC LIMIT 5").fetchall()
    return {"members": members, "recent_changes": [r["event"] for r in changes]}


def admin_plugins(db):
    result = []
    for p in db.execute("SELECT * FROM plugins ORDER BY name").fetchall():
        rows = db.execute("SELECT name, value FROM settings WHERE plugin = ?", (p["name"],))
        result.append({"name": p["name"], "version": p["version"], "enabled": bool(p["enabled"]),
                       "settings": {r["name"]: r["value"] for r in rows}})
    return result
