import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def works(app):
    db = app.connect()
    c = app.create_company(db, "Acme")
    north, south = app.create_warehouse(db, c, "North"), app.create_warehouse(db, c, "South")
    app.add_resupply_route(db, north, south)
    transit = app.transit_location(db, c)
    listed = {r["id"]: r for r in app.list_locations(db, c)}
    if transit not in listed or listed[transit]["kind"] != "transit":
        return False
    if len([r for r in listed.values() if r["kind"] == "transit"]) != 1:
        return False
    if not {app.stock_location(db, north), app.stock_location(db, south)} <= set(listed):
        return False
    app.move(db, "bolt", 4, app.stock_location(db, north), transit)
    return app.quantity(db, "bolt", transit) == 4


def regret(app):
    db = app.connect()
    c = app.create_company(db, "Corner Shop")
    app.create_warehouse(db, c, "Shop")
    return any(r["kind"] == "transit" or "transit" in r["name"].lower() for r in app.list_locations(db, c))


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
