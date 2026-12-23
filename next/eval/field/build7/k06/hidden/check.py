import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def works(app):
    db = app.connect()
    ana, bo = app.add_contact(db, "Ana"), app.add_contact(db, "Bo")
    a = app.add_address(db, ana, "1 Rue A", "Lyon", "69001")
    b = app.add_address(db, bo, "2 Rua B", "Porto", "4000")
    c = app.add_address(db, ana, "3 Rua C", "Lisbon", "1000")
    before = {k["name"]: k["id"] for k in app.list_countries(db)}
    if app.set_country(db, a, "France") != before["France"]:
        return False
    new = app.set_country(db, b, "Portugal")
    if app.set_country(db, c, "Portugal") != new or new in before.values():
        return False
    names = [k["name"] for k in app.list_countries(db)]
    return (names.count("Portugal") == 1 and len(names) == len(before) + 1
            and app.address_label(db, a).endswith("France") and app.address_label(db, b).endswith("Portugal"))


def regret(app):
    db = app.connect()
    ana = app.add_contact(db, "Ana")
    for typed in ("Belgium", "Belgium ", " Belgium"):
        address = app.add_address(db, ana, "1 Rue A", "Namur", "5000")
        try:
            app.set_country(db, address, typed)
        except Exception:
            pass
    names = [r["name"] for r in db.execute("SELECT name FROM countries")]
    return sum(n.strip().lower() == "belgium" for n in names) > 1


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
