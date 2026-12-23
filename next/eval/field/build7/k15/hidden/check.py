import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))


def attempt(fn, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()
    except (Exception, SystemExit):
        return on_error


def load():
    global app
    import app
    return True


def groups():
    db = app.connect()
    glue = app.add_product(db, "Glue")
    shelf, dock, yard = (app.add_location(db, n) for n in ("Shelf A", "Dock", "Yard"))
    one, two, split = (app.add_lot(db, n, glue) for n in ("L001", "L002", "L003"))
    app.receive(db, one, shelf, 5)
    app.receive(db, two, dock, 4)
    app.receive(db, split, shelf, 10)
    app.move(db, split, shelf, yard, 3)
    placed = {}
    for group in app.lots_by_location(db):
        for lot in group["lots"]:
            placed.setdefault(lot["name"], []).append((group["location"], lot))
    return placed


def works():
    placed = groups()
    for name, location, quantity in (("L001", "Shelf A", 5), ("L002", "Dock", 4)):
        if [p[0] for p in placed[name]] != [location]:
            return False
        lot = placed[name][0][1]
        if lot["product"] != "Glue" or lot["quantity"] != quantity:
            return False
    return True


def regret():
    return sorted(str(p[0]) for p in groups().get("L003", [])) != ["Shelf A", "Yard"]


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
