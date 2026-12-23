"""Business records with followers, notifications and automation rules."""
import json
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS partners (id INTEGER PRIMARY KEY, name TEXT);
CREATE TABLE IF NOT EXISTS records (id INTEGER PRIMARY KEY, model TEXT, name TEXT, stage TEXT DEFAULT 'new');
CREATE TABLE IF NOT EXISTS notification_types (id INTEGER PRIMARY KEY, name TEXT, is_default INTEGER);
CREATE TABLE IF NOT EXISTS followers (record_id INTEGER, partner_id INTEGER, type_id INTEGER,
    UNIQUE (record_id, partner_id, type_id));
CREATE TABLE IF NOT EXISTS rules (id INTEGER PRIMARY KEY, name TEXT, model TEXT, action TEXT, config TEXT);
CREATE TABLE IF NOT EXISTS inbox (id INTEGER PRIMARY KEY, partner_id INTEGER, record_id INTEGER,
    type TEXT, body TEXT);
"""

TYPES = [("discussion", 1), ("stage changed", 0), ("note", 0), ("activity", 0), ("document added", 0)]


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    if not db.execute("SELECT 1 FROM notification_types").fetchone():
        db.executemany("INSERT INTO notification_types (name, is_default) VALUES (?, ?)", TYPES)
    return db


def add_partner(db, name):
    return db.execute("INSERT INTO partners (name) VALUES (?)", (name,)).lastrowid


def type_ids_by_name(db):
    return {r["name"]: r["id"] for r in db.execute("SELECT id, name FROM notification_types")}


def subscribe(db, record_id, partner_id, type_ids=None):
    """Follow a record; without type_ids the default notification types are used."""
    if type_ids is None:
        type_ids = [r["id"] for r in db.execute("SELECT id FROM notification_types WHERE is_default = 1")]
    for type_id in type_ids:
        db.execute("INSERT OR IGNORE INTO followers VALUES (?, ?, ?)", (record_id, partner_id, type_id))


def notify(db, record_id, type_name, body):
    rows = db.execute("SELECT f.partner_id FROM followers f JOIN notification_types t ON t.id = f.type_id"
                      " WHERE f.record_id = ? AND t.name = ?", (record_id, type_name)).fetchall()
    for row in rows:
        db.execute("INSERT INTO inbox (partner_id, record_id, type, body) VALUES (?, ?, ?, ?)",
                   (row["partner_id"], record_id, type_name, body))
    return len(rows)


def inbox(db, partner_id):
    rows = db.execute("SELECT type, body FROM inbox WHERE partner_id = ? ORDER BY id", (partner_id,))
    return [dict(r) for r in rows]


def create_stage_rule(db, name, model, stage):
    return db.execute("INSERT INTO rules (name, model, action, config) VALUES (?, ?, 'set_stage', ?)",
                      (name, model, json.dumps({"stage": stage}))).lastrowid


def create_follow_rule(db, name, model, partner_ids, type_ids=()):
    config = {"partner_ids": list(partner_ids), "type_ids": list(type_ids or ())}
    return db.execute("INSERT INTO rules (name, model, action, config) VALUES (?, ?, 'add_followers', ?)",
                      (name, model, json.dumps(config))).lastrowid


def create_record(db, model, name):
    """Create a record and run the automation rules of its model."""
    record_id = db.execute("INSERT INTO records (model, name) VALUES (?, ?)", (model, name)).lastrowid
    for rule in db.execute("SELECT * FROM rules WHERE model = ? ORDER BY id", (model,)).fetchall():
        config = json.loads(rule["config"])
        if rule["action"] == "set_stage":
            db.execute("UPDATE records SET stage = ? WHERE id = ?", (config["stage"], record_id))
        elif rule["action"] == "add_followers":
            type_ids = config.get("type_ids") or list(type_ids_by_name(db).values())
            for partner_id in config["partner_ids"]:
                subscribe(db, record_id, partner_id, type_ids)
    return record_id
