import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def names(app, db, kind, text=""):
    return [c["name"] for c in app.contact_choices(db, kind, text)]


def offered_first(got, wanted):
    """The wanted contacts are offered, ahead of any other contact that is listed."""
    return sorted(got[:len(wanted)]) == sorted(wanted) and len(got) == len(set(got))


def works(app):
    db = app.connect()
    for name, customer, supplier in (("Acorn Oak Mill", False, True), ("Blue Cafe", True, False),
                                     ("Oak Bank", True, True)):
        app.set_flags(db, app.add_contact(db, name), customer, supplier)
    typed = names(app, db, "quotation", "oak")
    return (offered_first(names(app, db, "quotation"), ["Blue Cafe", "Oak Bank"])
            and offered_first(names(app, db, "purchase"), ["Acorn Oak Mill", "Oak Bank"])
            and offered_first(typed, ["Oak Bank"]) and "Blue Cafe" not in typed)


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
