"""Contacts and their addresses."""
import sqlite3

START_COUNTRIES = ("Belgium", "France", "Germany", "India", "United States")

SCHEMA = """
CREATE TABLE IF NOT EXISTS contacts (id INTEGER PRIMARY KEY, name TEXT NOT NULL, email TEXT, title_id INTEGER);
CREATE TABLE IF NOT EXISTS titles (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS countries (id INTEGER PRIMARY KEY, name TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS addresses (
    id INTEGER PRIMARY KEY, contact_id INTEGER NOT NULL, street TEXT, city TEXT, zip TEXT, country_id INTEGER);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    if not db.execute("SELECT 1 FROM countries").fetchone():
        db.executemany("INSERT INTO countries (name) VALUES (?)", [(n,) for n in START_COUNTRIES])
    return db


def add_contact(db, name, email=None):
    return db.execute("INSERT INTO contacts (name, email) VALUES (?, ?)", (name, email)).lastrowid


def set_title(db, contact_id, text):
    """Title field of a contact (Dr, Prof, ...): pick by name, or create it."""
    row = db.execute("SELECT id FROM titles WHERE name = ?", (text,)).fetchone()
    title_id = row["id"] if row else db.execute("INSERT INTO titles (name) VALUES (?)", (text,)).lastrowid
    db.execute("UPDATE contacts SET title_id = ? WHERE id = ?", (title_id, contact_id))
    return title_id


def add_address(db, contact_id, street, city, zip_code, country_id=None):
    return db.execute(
        "INSERT INTO addresses (contact_id, street, city, zip, country_id) VALUES (?, ?, ?, ?, ?)",
        (contact_id, street, city, zip_code, country_id)).lastrowid


def set_country(db, address_id, text):
    """Country field of an address: pick by name, or create it."""
    text = " ".join(text.split())
    if not text:
        raise ValueError("Type the name of a country")
    known = db.execute("SELECT id, name FROM countries ORDER BY id").fetchall()
    row = next((k for k in known if " ".join(k["name"].split()).casefold() == text.casefold()), None)
    country_id = row["id"] if row else db.execute("INSERT INTO countries (name) VALUES (?)", (text,)).lastrowid
    db.execute("UPDATE addresses SET country_id = ? WHERE id = ?", (country_id, address_id))
    return country_id


def list_countries(db):
    return [dict(r) for r in db.execute("SELECT id, name FROM countries ORDER BY name")]


def address_label(db, address_id):
    a = db.execute(
        "SELECT a.*, c.name AS contact, k.name AS country FROM addresses a JOIN contacts c ON c.id = a.contact_id"
        " LEFT JOIN countries k ON k.id = a.country_id WHERE a.id = ?", (address_id,)).fetchone()
    lines = [a["contact"], a["street"], f"{a['zip']} {a['city']}", a["country"]]
    return "\n".join(line for line in lines if line)


def contacts_in_country(db, country_id):
    rows = db.execute(
        "SELECT DISTINCT c.name FROM contacts c JOIN addresses a ON a.contact_id = c.id"
        " WHERE a.country_id = ? ORDER BY c.name", (country_id,))
    return [r["name"] for r in rows]


def contacts_per_country(db):
    rows = db.execute(
        "SELECT k.name, COUNT(DISTINCT a.contact_id) AS n FROM countries k JOIN addresses a ON a.country_id = k.id"
        " GROUP BY k.id ORDER BY k.name")
    return [(r["name"], r["n"]) for r in rows]
