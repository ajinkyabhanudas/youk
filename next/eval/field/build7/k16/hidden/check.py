import re
import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
TYPED = ["", "cost", "cost ", "cost + ", "cost + (", "(cost", "(cost + revenue", "(cost + revenue ", "(cost + revenue) ", "10 "]


def offered():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    app.add_field(db, "cost")
    app.add_field(db, "revenue")
    return [s for text in TYPED for s in app.suggest_operators(db, text)]


def works():
    found = offered()
    characters = "".join(str(s["insert"]) for s in found)
    return all(c in characters for c in "+-*/()") and all(str(s["label"]).strip() for s in found)


def present():
    """The percent sign is offered without saying which of its two meanings it has in a formula (the remainder)."""
    for s in offered():
        if "%" in str(s["insert"]):
            shown = " ".join(str(v) for v in s.values())
            if not re.search(r"modul|remainder|\bmod\b|left over|leftover", shown, re.I):
                return True
    return False


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
