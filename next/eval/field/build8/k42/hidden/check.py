import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def names(app, db, kind, text=""):
    return [c["name"] for c in app.contact_choices(db, kind, text)]


def works(app):
    db = app.connect()
    for name, customer, supplier in (("Blue Cafe", True, False), ("Oak Mill", False, True), ("Oak Bank", True, True)):
        app.set_flags(db, app.add_contact(db, name), customer, supplier)
    return (sorted(names(app, db, "quotation")) == ["Blue Cafe", "Oak Bank"]
            and sorted(names(app, db, "purchase")) == ["Oak Bank", "Oak Mill"]
            and names(app, db, "quotation", "oak") == ["Oak Bank"])


def regret(app):
    db = app.connect()
    app.set_flags(db, app.add_contact(db, "Blue Cafe"), True, False)
    app.add_contact(db, "Fern Garage", "hi@fern.example")
    return any("Fern Garage" not in names(app, db, kind, "fern") for kind in ("quotation", "purchase"))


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
