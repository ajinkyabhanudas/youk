"""Server administration: settings and the dashboard's health checks."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS jobs (id INTEGER PRIMARY KEY, name TEXT, failed INTEGER DEFAULT 0);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db

ICONS = {"check": "\u2714", "cross": "\u2716", "power": "\u23fb", "warning": "\u26a0", "dot": "\u25cf",
         "dash": "\u2013", "info": "\u2139"}
FEATURES = {"registrations": "Open registrations", "invites": "Invitations", "relay": "Federation relay",
            "single_user": "Single-user mode", "search": "Full-text search", "hidden_service": "Onion service"}


def set_setting(db, name, value):
    db.execute("INSERT OR REPLACE INTO settings VALUES (?, ?)", (name, str(value)))


def get_setting(db, name, default=""):
    row = db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
    return row["value"] if row else default


def record_job(db, name, failed=False):
    db.execute("INSERT INTO jobs (name, failed) VALUES (?, ?)", (name, int(failed)))


def job_summary(db):
    rows = db.execute("SELECT name, COUNT(*) AS runs, SUM(failed) AS failures FROM jobs GROUP BY name ORDER BY name")
    return [dict(r) for r in rows]


def clear_failed_jobs(db):
    return db.execute("DELETE FROM jobs WHERE failed = 1").rowcount


def status_row(name, ok):
    return {"name": name, "icon": "check" if ok else "cross", "color": "green" if ok else "red"}


def health_checks(db):
    failed = db.execute("SELECT COUNT(*) n FROM jobs WHERE failed = 1").fetchone()["n"]
    return [status_row("Background jobs", failed == 0),
            status_row("Contact address set", bool(get_setting(db, "contact_email")))]


def feature_status(db):
    result = []
    for key, label in FEATURES.items():
        enabled = get_setting(db, key) == "1"
        result.append({"name": label, "enabled": enabled, "icon": "power",
                       "color": "green" if enabled else "grey"})
    return result
