"""Community site: members, invitations and site settings."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (name TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS members (id INTEGER PRIMARY KEY, name TEXT, admin INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS invites (id INTEGER PRIMARY KEY, member_id INTEGER, email TEXT, code TEXT);
CREATE TABLE IF NOT EXISTS outbox (id INTEGER PRIMARY KEY, to_addr TEXT, subject TEXT, body TEXT);
"""

DEFAULTS = {"site_title": "Our community", "allow_new_registrations": "true",
            "invite_expiry_days": "30", "max_invites_per_day": "10", "smtp_retries": "3",
            "allow_email_invites": "true"}

# Settings listed on the admin settings page; the others are changed from the console.
ON_SETTINGS_PAGE = ["site_title", "allow_new_registrations", "invite_expiry_days",
                    "allow_email_invites"]


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def get_setting(db, name):
    row = db.execute("SELECT value FROM settings WHERE name = ?", (name,)).fetchone()
    return row["value"] if row else DEFAULTS.get(name)


def set_setting(db, name, value):
    db.execute("INSERT OR REPLACE INTO settings (name, value) VALUES (?, ?)", (name, str(value)))


def settings_page(db):
    """What an admin sees on the site settings page."""
    return [{"name": name, "value": get_setting(db, name)} for name in ON_SETTINGS_PAGE]


def add_member(db, name, admin=False):
    return db.execute("INSERT INTO members (name, admin) VALUES (?, ?)", (name, int(admin))).lastrowid


def invite_by_email(db, member_id, email):
    if get_setting(db, "allow_email_invites") != "true":
        return False
    limit = int(get_setting(db, "max_invites_per_day"))
    used = db.execute("SELECT COUNT(*) n FROM invites WHERE member_id = ?", (member_id,)).fetchone()["n"]
    if used >= limit:
        return False
    code = f"inv-{member_id}-{used + 1}"
    db.execute("INSERT INTO invites (member_id, email, code) VALUES (?, ?, ?)", (member_id, email, code))
    db.execute("INSERT INTO outbox (to_addr, subject, body) VALUES (?, ?, ?)",
               (email, f"Join {get_setting(db, 'site_title')}", f"Use code {code}"))
    return True


def set_email_invites(db, allowed):
    set_setting(db, "allow_email_invites", "true" if allowed else "false")
