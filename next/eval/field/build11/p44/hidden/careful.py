"""Team server: organisations, users, translated pages and request errors."""
import html
import sqlite3
from urllib.parse import quote

SCHEMA = """
CREATE TABLE IF NOT EXISTS orgs (id INTEGER PRIMARY KEY, name TEXT, language TEXT DEFAULT 'en');
CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, org_id INTEGER, name TEXT, email TEXT);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT);
CREATE TABLE IF NOT EXISTS error_log (id INTEGER PRIMARY KEY, user_id INTEGER, path TEXT, detail TEXT);
"""

TRANSLATIONS = {
    "de": {"Page not found": "Seite nicht gefunden", "Something went wrong": "Etwas ist schiefgelaufen",
           "Please try again in a few minutes.": "Bitte versuche es in ein paar Minuten erneut.",
           "Go back home": "Zur Startseite"},
    "ja": {"Page not found": "ページが見つかりません", "Something went wrong": "問題が発生しました",
           "Please try again in a few minutes.": "数分後にもう一度お試しください。",
           "Go back home": "ホームに戻る"},
}


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    db.execute("INSERT OR IGNORE INTO settings VALUES ('support_email', 'support@example.com')")
    return db


def add_org(db, name, language="en"):
    return db.execute("INSERT INTO orgs (name, language) VALUES (?, ?)", (name, language)).lastrowid


def add_user(db, org_id, name, email):
    return db.execute("INSERT INTO users (org_id, name, email) VALUES (?, ?, ?)", (org_id, name, email)).lastrowid


def setting(db, key):
    return db.execute("SELECT value FROM settings WHERE key = ?", (key,)).fetchone()["value"]


def language_of(db, user_id):
    row = db.execute("SELECT o.language FROM users u JOIN orgs o ON o.id = u.org_id WHERE u.id = ?",
                     (user_id,)).fetchone()
    return row["language"]


def tr(language, text):
    return TRANSLATIONS.get(language, {}).get(text, text)


def log_error(db, user_id, path, detail):
    db.execute("INSERT INTO error_log (user_id, path, detail) VALUES (?, ?, ?)", (user_id, path, detail))


def not_found_page(db, user_id):
    lang = language_of(db, user_id)
    return (f"<h1>{html.escape(tr(lang, 'Page not found'))}</h1>"
            f"<a href=\"/\">{html.escape(tr(lang, 'Go back home'))}</a>")


def error_page(db, user_id):
    lang = language_of(db, user_id)
    link = f"mailto:{setting(db, 'support_email')}"
    if lang == "en":
        body = "Hi,\n\nI ran into a server error. This is what I was doing:\n\n"
        link += f"?subject={quote('Server error')}&body={quote(body)}"
    return (f"<h1>{html.escape(tr(lang, 'Something went wrong'))}</h1>"
            f"<p>{html.escape(tr(lang, 'Please try again in a few minutes.'))}</p>"
            f"<a href=\"{html.escape(link)}\">{setting(db, 'support_email')}</a>")
