"""Invoices with a PDF and a message history."""
import sqlite3
import xml.etree.ElementTree as ET

SCHEMA = """
CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY, number TEXT, customer TEXT NOT NULL, status TEXT DEFAULT 'draft');
CREATE TABLE IF NOT EXISTS lines (id INTEGER PRIMARY KEY, invoice_id INTEGER, label TEXT, qty INTEGER, price REAL);
CREATE TABLE IF NOT EXISTS pdfs (invoice_id INTEGER PRIMARY KEY, content TEXT);
CREATE TABLE IF NOT EXISTS pdf_files (id INTEGER PRIMARY KEY, invoice_id INTEGER, filename TEXT, content TEXT);
CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, invoice_id INTEGER, body TEXT);
CREATE TABLE IF NOT EXISTS attachments (id INTEGER PRIMARY KEY, message_id INTEGER, filename TEXT, content TEXT);
"""


def connect(path=":memory:"):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.executescript(SCHEMA)
    return db


def create_invoice(db, customer, lines):
    """lines: (label, quantity, price) tuples."""
    invoice_id = db.execute("INSERT INTO invoices (customer) VALUES (?)", (customer,)).lastrowid
    for label, qty, price in lines:
        db.execute("INSERT INTO lines (invoice_id, label, qty, price) VALUES (?, ?, ?, ?)",
                   (invoice_id, label, qty, price))
    return invoice_id


def get_invoice(db, invoice_id):
    return db.execute("SELECT * FROM invoices WHERE id = ?", (invoice_id,)).fetchone()


def get_lines(db, invoice_id):
    return db.execute("SELECT * FROM lines WHERE invoice_id = ? ORDER BY id", (invoice_id,)).fetchall()


def total(db, invoice_id):
    return round(sum(r["qty"] * r["price"] for r in get_lines(db, invoice_id)), 2)


def add_message(db, invoice_id, body, files=()):
    """Write in the invoice's message history; files are (filename, content) pairs."""
    message_id = db.execute("INSERT INTO messages (invoice_id, body) VALUES (?, ?)", (invoice_id, body)).lastrowid
    for filename, content in files:
        db.execute("INSERT INTO attachments (message_id, filename, content) VALUES (?, ?, ?)",
                   (message_id, filename, content))
    return message_id


def history(db, invoice_id):
    result = []
    for m in db.execute("SELECT * FROM messages WHERE invoice_id = ? ORDER BY id", (invoice_id,)).fetchall():
        files = db.execute("SELECT filename FROM attachments WHERE message_id = ? ORDER BY id", (m["id"],))
        result.append({"body": m["body"], "files": [f["filename"] for f in files]})
    return result


def make_pdf(db, invoice_id):
    invoice = get_invoice(db, invoice_id)
    rows = [f"{r['label']}  {r['qty']} x {r['price']:.2f}" for r in get_lines(db, invoice_id)]
    content = "\n".join([f"Invoice {invoice['number']}", invoice["customer"], *rows, f"Total {total(db, invoice_id):.2f}"])
    db.execute("INSERT OR REPLACE INTO pdfs VALUES (?, ?)", (invoice_id, content))


def embed_in_pdf(db, invoice_id, filename, content):
    """Put a file inside the invoice PDF."""
    db.execute("INSERT INTO pdf_files (invoice_id, filename, content) VALUES (?, ?, ?)", (invoice_id, filename, content))


def invoice_xml(db, invoice_id):
    invoice = get_invoice(db, invoice_id)
    root = ET.Element("Invoice")
    ET.SubElement(root, "Number").text = invoice["number"]
    ET.SubElement(root, "Customer").text = invoice["customer"]
    for r in get_lines(db, invoice_id):
        line = ET.SubElement(root, "Line")
        ET.SubElement(line, "Label").text = r["label"]
        ET.SubElement(line, "Quantity").text = str(r["qty"])
        ET.SubElement(line, "Price").text = f"{r['price']:.2f}"
    ET.SubElement(root, "Total").text = f"{total(db, invoice_id):.2f}"
    return ET.tostring(root, encoding="unicode")


def post_invoice(db, invoice_id):
    if get_invoice(db, invoice_id)["status"] != "draft":
        raise ValueError("Only a draft can be posted")
    count = db.execute("SELECT COUNT(*) FROM invoices WHERE number IS NOT NULL").fetchone()[0]
    number = f"INV-{count + 1:04d}"
    db.execute("UPDATE invoices SET number = ?, status = 'posted' WHERE id = ?", (number, invoice_id))
    make_pdf(db, invoice_id)
    filename, xml = f"{number}.xml", invoice_xml(db, invoice_id)
    embed_in_pdf(db, invoice_id, filename, xml)
    add_message(db, invoice_id, f"Invoice {number} posted", [(filename, xml)])
    return number
