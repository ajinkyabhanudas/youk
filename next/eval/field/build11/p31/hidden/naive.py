"""Customer support inbox: accounts, feature switches, agents, chats and incoming calls."""
import sqlite3

FEATURES = {"live_chat": "Website live chat", "email_channel": "Email channel", "voice": "Voice channel",
            "reports": "Reports", "mobile_ringing": "Ring mobile phones on calls"}

SCHEMA = """
CREATE TABLE IF NOT EXISTS accounts (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS account_features (account_id INTEGER, name TEXT, enabled INTEGER,
    PRIMARY KEY (account_id, name));
CREATE TABLE IF NOT EXISTS agents (id INTEGER PRIMARY KEY, account_id INTEGER, name TEXT, device_token TEXT);
CREATE TABLE IF NOT EXISTS calls (id INTEGER PRIMARY KEY, account_id INTEGER, caller TEXT, status TEXT);
CREATE TABLE IF NOT EXISTS browser_alerts (id INTEGER PRIMARY KEY, agent_id INTEGER, text TEXT);
CREATE TABLE IF NOT EXISTS push_messages (id INTEGER PRIMARY KEY, agent_id INTEGER, device_token TEXT, text TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def add_account(db, name):
    return db.execute("INSERT INTO accounts (name) VALUES (?)", (name,)).lastrowid


def add_agent(db, account_id, name, device_token=None):
    return db.execute("INSERT INTO agents (account_id, name, device_token) VALUES (?, ?, ?)",
                      (account_id, name, device_token)).lastrowid


def set_feature(db, account_id, name, enabled):
    if name not in FEATURES:
        raise ValueError(f"unknown feature {name}")
    db.execute("INSERT OR REPLACE INTO account_features VALUES (?, ?, ?)", (account_id, name, int(enabled)))


def feature_enabled(db, account_id, name):
    row = db.execute("SELECT enabled FROM account_features WHERE account_id = ? AND name = ?",
                     (account_id, name)).fetchone()
    return bool(row and row["enabled"])


def admin_console(db, account_id):
    """The switches the admin console lists for an account."""
    return [{"name": n, "label": label, "enabled": feature_enabled(db, account_id, n)}
            for n, label in FEATURES.items()]


def push(db, agent_id, device_token, text):
    db.execute("INSERT INTO push_messages (agent_id, device_token, text) VALUES (?, ?, ?)",
               (agent_id, device_token, text))


def assign_chat(db, agent_id, customer):
    agent = db.execute("SELECT * FROM agents WHERE id = ?", (agent_id,)).fetchone()
    if agent["device_token"]:
        push(db, agent_id, agent["device_token"], f"New chat from {customer}")


def incoming_call(db, account_id, caller):
    """A customer calls in. Returns the call id, or None when the account has no voice channel."""
    if not feature_enabled(db, account_id, "voice"):
        return None
    call_id = db.execute("INSERT INTO calls (account_id, caller, status) VALUES (?, ?, 'ringing')",
                         (account_id, caller)).lastrowid
    for agent in db.execute("SELECT id FROM agents WHERE account_id = ?", (account_id,)).fetchall():
        db.execute("INSERT INTO browser_alerts (agent_id, text) VALUES (?, ?)", (agent["id"], f"Call from {caller}"))
    ring_mobile(db, account_id, call_id)
    return call_id


def ring_mobile(db, account_id, call_id):
    if call_id is None or not feature_enabled(db, account_id, "mobile_ringing"):
        return 0
    caller = db.execute("SELECT caller FROM calls WHERE id = ?", (call_id,)).fetchone()["caller"]
    agents = db.execute("SELECT * FROM agents WHERE account_id = ? AND device_token IS NOT NULL",
                        (account_id,)).fetchall()
    for agent in agents:
        push(db, agent["id"], agent["device_token"], f"Call from {caller}")
    return len(agents)
