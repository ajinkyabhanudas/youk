"""Project management accounts, with people coming in from the company directory."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, login TEXT UNIQUE NOT NULL, name TEXT, mail TEXT,
    source TEXT NOT NULL DEFAULT 'local', status TEXT NOT NULL DEFAULT 'active');
CREATE TABLE IF NOT EXISTS account_log (id INTEGER PRIMARY KEY, user_id INTEGER, change TEXT, made_by TEXT);
CREATE TABLE IF NOT EXISTS memberships (user_id INTEGER, project TEXT, role TEXT, UNIQUE (user_id, project));
"""


def init(db):
    db.executescript(SCHEMA)


def add_user(db, login, name, mail, made_by="admin"):
    """Create a local account by hand."""
    user_id = db.execute("INSERT INTO users (login, name, mail) VALUES (?, ?, ?)", (login, name, mail)).lastrowid
    log(db, user_id, "created", made_by)
    return user_id


def log(db, user_id, change, made_by):
    db.execute("INSERT INTO account_log (user_id, change, made_by) VALUES (?, ?, ?)", (user_id, change, made_by))


def set_status(db, user_id, status, made_by):
    """Used by the administration page. Status is 'active' or 'inactive'."""
    if status not in ("active", "inactive"):
        raise ValueError("Unknown status: " + status)
    db.execute("UPDATE users SET status = ? WHERE id = ?", (status, user_id))
    log(db, user_id, status, made_by)


def get_user(db, login):
    row = db.execute("SELECT id, login, name, mail, source, status FROM users WHERE login = ?", (login,)).fetchone()
    return dict(zip(("id", "login", "name", "mail", "source", "status"), row)) if row else None


def can_sign_in(db, login):
    user = get_user(db, login)
    return bool(user) and user["status"] == "active"


def sync_directory(db, entries):
    """Nightly sync. Entries are all people in the directory, as dicts with login, name and mail."""
    for entry in entries:
        user = get_user(db, entry["login"])
        if user is None:
            user_id = db.execute("INSERT INTO users (login, name, mail, source) VALUES (?, ?, ?, 'directory')",
                                 (entry["login"], entry["name"], entry["mail"])).lastrowid
            log(db, user_id, "created", "directory sync")
        elif user["source"] == "directory" and (user["name"], user["mail"]) != (entry["name"], entry["mail"]):
            db.execute("UPDATE users SET name = ?, mail = ? WHERE id = ?", (entry["name"], entry["mail"], user["id"]))
            log(db, user["id"], "details updated", "directory sync")
        if user and user["source"] == "directory" and user["status"] == "inactive" and switched_off_by_sync(db, user["id"]):
            set_status(db, user["id"], "active", "directory sync")
    found = {entry["login"] for entry in entries}
    for user_id, login in db.execute("SELECT id, login FROM users WHERE source = 'directory' "
                                     "AND status = 'active'").fetchall():
        if login not in found:
            set_status(db, user_id, "inactive", "directory sync")


def add_to_project(db, user_id, project, role="member"):
    db.execute("INSERT OR REPLACE INTO memberships VALUES (?, ?, ?)", (user_id, project, role))


def project_members(db, project):
    rows = db.execute("SELECT u.name FROM memberships m JOIN users u ON u.id = m.user_id "
                      "WHERE m.project = ? AND u.status = 'active' ORDER BY u.name", (project,))
    return [r[0] for r in rows]


def account_history(db, user_id):
    return db.execute("SELECT change, made_by FROM account_log WHERE user_id = ? ORDER BY id", (user_id,)).fetchall()


def switched_off_by_sync(db, user_id):
    row = db.execute("SELECT made_by FROM account_log WHERE user_id = ? AND change = 'inactive' "
                     "ORDER BY id DESC LIMIT 1", (user_id,)).fetchone()
    return row is not None and row[0] == "directory sync"
