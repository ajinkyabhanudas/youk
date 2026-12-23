"""Business suite users, access groups and installed apps."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, login TEXT UNIQUE, kind TEXT, active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS access_groups (id INTEGER PRIMARY KEY, name TEXT UNIQUE, app TEXT, level TEXT);
CREATE TABLE IF NOT EXISTS user_groups (user_id INTEGER, group_id INTEGER, UNIQUE (user_id, group_id));
CREATE TABLE IF NOT EXISTS apps (name TEXT PRIMARY KEY, installed_by INTEGER);
"""

CATALOGUE = {
    "sales": [("sales user", "user"), ("sales manager", "manager")],
    "expenses": [("expenses user", "user"), ("expenses manager", "manager")],
    "documents": [("documents user", "user"), ("documents manager", "manager")],
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    create_group(db, "employee")
    if not db.execute("SELECT 1 FROM users WHERE kind = 'template'").fetchone():
        grant(db, db.execute("INSERT INTO users (login, kind) VALUES ('template', 'template')").lastrowid, "employee")
    return db


def template_id(db):
    return db.execute("SELECT id FROM users WHERE kind = 'template'").fetchone()["id"]


def template_rights(db):
    return rights(db, template_id(db))


def change_template(db, add=(), remove=()):
    """Change the default rights and apply the change to every internal user."""
    users = [r["id"] for r in db.execute("SELECT id FROM users WHERE kind IN ('internal', 'template')")]
    for user_id in users:
        for group in add:
            grant(db, user_id, group)
        for group in remove:
            revoke(db, user_id, group)
    return template_rights(db)


def create_group(db, name, app=None, level="user"):
    db.execute("INSERT OR IGNORE INTO access_groups (name, app, level) VALUES (?, ?, ?)", (name, app, level))


def grant(db, user_id, group):
    row = db.execute("SELECT id FROM access_groups WHERE name = ?", (group,)).fetchone()
    if row is None:
        raise ValueError("Unknown group: " + group)
    db.execute("INSERT OR IGNORE INTO user_groups VALUES (?, ?)", (user_id, row["id"]))


def revoke(db, user_id, group):
    db.execute("DELETE FROM user_groups WHERE user_id = ? AND group_id ="
               " (SELECT id FROM access_groups WHERE name = ?)", (user_id, group))


def rights(db, user_id):
    rows = db.execute("SELECT g.name FROM user_groups ug JOIN access_groups g ON g.id = ug.group_id"
                      " WHERE ug.user_id = ? ORDER BY g.name", (user_id,))
    return [r["name"] for r in rows]


def create_user(db, login, kind="internal"):
    """kind is 'internal' for employees or 'portal' for customers."""
    user_id = db.execute("INSERT INTO users (login, kind) VALUES (?, ?)", (login, kind)).lastrowid
    if kind == "internal":
        for group in template_rights(db):
            grant(db, user_id, group)
    return user_id


def deactivate(db, user_id):
    db.execute("UPDATE users SET active = 0 WHERE id = ?", (user_id,))


def list_users(db, kind="internal"):
    rows = db.execute("SELECT login FROM users WHERE kind = ? AND active = 1 ORDER BY login", (kind,))
    return [r["login"] for r in rows]


def app_groups(db, app):
    return [r["name"] for r in db.execute("SELECT name FROM access_groups WHERE app = ? ORDER BY id", (app,))]


def install_app(db, app, installer_id):
    """Create the app's access groups and give them to the person installing it."""
    db.execute("INSERT INTO apps VALUES (?, ?)", (app, installer_id))
    for name, level in CATALOGUE[app]:
        create_group(db, name, app, level)
    for name in app_groups(db, app):
        grant(db, installer_id, name)
    change_template(db, add=[name for name, level in CATALOGUE[app] if level == "user"])


def installed_apps(db):
    return [r["name"] for r in db.execute("SELECT name FROM apps ORDER BY name")]
