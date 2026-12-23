"""Chat server: users, channels, messages and server-side plugins."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS config (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, name TEXT, role TEXT);
CREATE TABLE IF NOT EXISTS channels (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, channel_id INTEGER, user_id INTEGER, text TEXT);
CREATE TABLE IF NOT EXISTS plugins (id TEXT PRIMARY KEY, active INTEGER, state TEXT, restarts INTEGER DEFAULT 0);
CREATE TABLE IF NOT EXISTS server_log (id INTEGER PRIMARY KEY, line TEXT);
"""

DEFAULTS = {"site_name": "Chat", "plugins.enabled": "true", "plugins.health_check": "false"}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    for key, value in DEFAULTS.items():
        db.execute("INSERT OR IGNORE INTO config VALUES (?, ?)", (key, value))
    return db


def set_config(db, key, value):
    db.execute("INSERT OR REPLACE INTO config VALUES (?, ?)", (key, value))


def get_config(db, key):
    row = db.execute("SELECT value FROM config WHERE key = ?", (key,)).fetchone()
    return row["value"] if row else DEFAULTS.get(key)


def post_message(db, channel_id, user_id, text):
    return db.execute("INSERT INTO messages (channel_id, user_id, text) VALUES (?, ?, ?)",
                      (channel_id, user_id, text)).lastrowid


def install_plugin(db, plugin_id):
    db.execute("INSERT INTO plugins (id, active, state) VALUES (?, 1, 'running')", (plugin_id,))


def report_state(db, plugin_id, state):
    """The plugin host records what a ping of the plugin process returned."""
    db.execute("UPDATE plugins SET state = ? WHERE id = ?", (state, plugin_id))


def restart_plugin(db, plugin_id):
    db.execute("UPDATE plugins SET state = 'running', restarts = restarts + 1 WHERE id = ?", (plugin_id,))
    db.execute("INSERT INTO server_log (line) VALUES (?)", (f"restarted {plugin_id}",))


def check_health(db):
    """Restart active plugins that stopped answering. Returns their ids."""
    bad = [r["id"] for r in db.execute("SELECT id FROM plugins WHERE active = 1 AND state != 'running'")]
    for plugin_id in bad:
        restart_plugin(db, plugin_id)
    return bad


def supervise(db):
    """Called by the server every 30 seconds."""
    if get_config(db, "plugins.enabled") != "true":
        return []
    if get_config(db, "plugins.health_check") != "true":
        return []
    return check_health(db)
