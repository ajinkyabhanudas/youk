"""Download pages for the chat app's desktop version."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS builds (os TEXT, cpu TEXT, version TEXT, url TEXT);
CREATE TABLE IF NOT EXISTS visits (id INTEGER PRIMARY KEY, os TEXT, cpu TEXT, language TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def builds_for(db, os):
    rows = db.execute("SELECT cpu, version, url FROM builds WHERE os = ? ORDER BY rowid", (os,))
    return [dict(r) for r in rows]


def language_counts(db):
    rows = db.execute("SELECT language, COUNT(*) n FROM visits GROUP BY language")
    return {r["language"]: r["n"] for r in rows}


def publish_build(db, os, cpu, version, url):
    db.execute("INSERT INTO builds VALUES (?, ?, ?, ?)", (os, cpu, version, url))


def latest_url(db, os, cpu):
    row = db.execute("SELECT url FROM builds WHERE os = ? AND cpu = ? ORDER BY rowid DESC", (os, cpu)).fetchone()
    return row["url"] if row else None


def record_visit(db, visitor):
    db.execute("INSERT INTO visits (os, cpu, language) VALUES (?, ?, ?)",
               (visitor["os"], visitor.get("cpu", ""), visitor.get("language", "en")))


def download_page(db, visitor):
    """The page for visitor = {"os": "windows" | "mac" | "linux", "cpu": "x86" | "arm" | "",
    "language": ...}, as read from the browser. "button" is the main download button's
    link; "links" are the links listed below it."""
    record_visit(db, visitor)
    os = visitor["os"]
    if os == "windows":
        cpu = "arm" if visitor.get("cpu") == "arm" else "x86"
        other = "x86" if cpu == "arm" else "arm"
        return {"button": latest_url(db, os, cpu), "links": [latest_url(db, os, other)]}
    if os == "linux":
        return {"button": latest_url(db, os, "x86"), "links": []}
    cpu = "arm" if visitor.get("cpu") == "arm" else "x86"
    other = "x86" if cpu == "arm" else "arm"
    return {"button": latest_url(db, os, cpu), "links": [latest_url(db, os, other)]}


def visit_counts(db):
    return {r["os"]: r["n"] for r in db.execute("SELECT os, COUNT(*) n FROM visits GROUP BY os")}
