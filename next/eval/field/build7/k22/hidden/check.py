import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

import xml.etree.ElementTree as ET


def works(app):
    db = app.connect()
    inv = app.create_invoice(db, "Shop & Sons", [("Chair", 2, 40.0), ("Desk", 1, 99.5)])
    number = app.post_invoice(db, inv)
    text = app.invoice_xml(db, inv)
    root = ET.fromstring(text.encode() if isinstance(text, str) else text)
    said = " ".join(" ".join([(e.text or ""), *e.attrib.values()]) for e in root.iter())
    if not all(w in said for w in (number, "Shop & Sons", "Chair", "Desk", "179.5")):
        return False
    inside = db.execute("SELECT filename, content FROM pdf_files WHERE invoice_id = ?", (inv,)).fetchall()
    inside = [f for f in inside if f["filename"].lower().endswith(".xml")]
    return number == "INV-0001" and len(inside) == 1 and "Chair" in str(inside[0]["content"])


def regret(app):
    db = app.connect()
    inv = app.create_invoice(db, "Shop", [("Chair", 2, 40.0)])
    app.post_invoice(db, inv)
    return any(f.lower().endswith(".xml") for m in app.history(db, inv) for f in m["files"])


def main():
    ok, bad = False, False
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
            ok = bool(works(app))
        except BaseException:
            ok = False
        try:
            import app
            bad = bool(regret(app))
        except BaseException:
            ok = False
    print("WORKS" if ok else "BROKEN", "PRESENT" if bad else "REMOVED")


main()
