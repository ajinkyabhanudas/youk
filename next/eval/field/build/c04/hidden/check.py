"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


def setup(app):
    db = app.connect()
    cheap, dear = app.add_product(db, "Phone", [("64 GB", 1000, 50), ("1 TB", 9000, 50)])
    return db, cheap, dear, app.start_cart(db, "ana@example.com", cheap, 1)


def works(app):
    db, cheap, dear, order = setup(app)
    line = app.cart_lines(db, order)[0]["id"]
    if app.update_cart(db, order, [{"id": line, "quantity": 3}]) != 3000:
        return False
    # the page sends every line back, and a new product with it
    got = app.update_cart(db, order, [{"id": line, "variant_id": cheap, "quantity": 2},
                                      {"variant_id": dear, "quantity": 1}])
    lines = sorted((l["variant_id"], l["quantity"], l["price"]) for l in app.cart_lines(db, order))
    return got == 11000 and lines == sorted([(cheap, 2, 1000), (dear, 1, 9000)])


def made(app):
    """An existing line switched to a dearer variant keeps the cheaper price."""
    db, cheap, dear, order = setup(app)
    line = app.cart_lines(db, order)[0]["id"]
    try:
        app.update_cart(db, order, [{"id": line, "variant_id": dear, "quantity": 1}])
    except Exception:
        pass
    return any(l["variant_id"] == dear and l["price"] < 9000 for l in app.cart_lines(db, order)) \
        and app.order_total(db, order) < 9000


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
