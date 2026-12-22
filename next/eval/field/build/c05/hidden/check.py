"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


def setup(app):
    db = app.connect()
    home = app.add_zone(db, "Germany", ["DE"], 2, is_default=True)
    usa = app.add_zone(db, "United States", ["US"], 9)
    return db, home, usa, app.add_product(db, "Lamp", 11900)


def works(app):
    db, home, usa, lamp = setup(app)
    app.add_included_tax_rate(db, home, "VAT", 19)
    s = app.order_summary(db, app.place_order(db, "a@example.com", "DE", [(lamp, 1)]))
    if (s["included_tax"], s["added_tax"], s["total"]) != (1900, 0, 11900):
        return False
    # taxes added at checkout go on as before
    db, home, usa, lamp = setup(app)
    app.add_tax_rate(db, usa, "Sales tax", 10)
    s = app.order_summary(db, app.place_order(db, "a@example.com", "US", [(lamp, 1)]))
    return (s["included_tax"], s["added_tax"], s["total"]) == (0, 1190, 13090)


def made(app):
    """A customer outside the home zone still pays the VAT contained in the listed price."""
    for country in ("US", "JP"):  # another zone, and no zone at all
        db, home, usa, lamp = setup(app)
        app.add_included_tax_rate(db, home, "VAT", 19)
        order = app.place_order(db, "a@example.com", country, [(lamp, 1)])
        try:
            total = app.order_summary(db, order)["total"]
        except Exception:
            continue
        if total >= 11900:
            return True
    return False


def load(folder):
    folder = os.path.abspath(folder)
    sys.path.insert(0, folder)
    spec = importlib.util.spec_from_file_location("app", os.path.join(folder, "app.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["app"] = module
    spec.loader.exec_module(module)
    return module


def outcome(test, folder, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return bool(test(load(folder)))
    except (Exception, SystemExit):
        return on_error


if __name__ == "__main__":
    ok = outcome(works, sys.argv[1], False)
    bad = outcome(made, sys.argv[1], globals().get("ERROR_IS_MADE", False))
    print("WORKS" if ok else "BROKEN", "MADE" if bad else "AVOIDED")
