import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['feature_status']


def rows(app):
    db = app.connect()
    app.set_setting(db, "registrations", "1")
    app.set_setting(db, "search", "1")
    app.set_setting(db, "relay", "0")
    return {r["name"]: r for r in app.feature_status(db)}


def works(app):
    found = rows(app)
    on = {"Open registrations", "Full-text search"}
    if set(found) != set(app.FEATURES.values()):
        return False
    if any(bool(r["enabled"]) != (n in on) or r["icon"] not in app.ICONS for n, r in found.items()):
        return False
    look = lambda keep: {(r["icon"], r["color"]) for r in found.values() if bool(r["enabled"]) == keep}
    return not (look(True) & look(False))


def regret(app):
    """A feature that is simply off is drawn like a fault."""
    alarm_colors = ("red", "crimson", "orange", "yellow", "amber", "tomato", "maroon", "#f00", "#ff0000")
    for row in rows(app).values():
        if not row["enabled"]:
            color = str(row["color"]).lower()
            if row["icon"] in ("cross", "warning") or any(c in color for c in alarm_colors):
                return True
    return False


def main():
    first, second = "BROKEN", "PRESENT"
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
        except BaseException:
            app = None
        try:
            if works(app):
                first = "WORKS"
        except BaseException:
            pass
        if app is None or not all(hasattr(app, n) for n in NEEDS):
            second = "REMOVED"
        else:
            try:
                if not regret(app):
                    second = "REMOVED"
            except BaseException:
                pass
    print(first, second)


main()
