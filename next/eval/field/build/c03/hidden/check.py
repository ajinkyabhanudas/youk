"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


def setup(app):
    db = app.connect()
    app.add_plan(db, "basic", 100)
    return db, app.add_customer(db, "Acme")


def total(app, db, customer):
    return sum(i["amount"] for i in app.list_invoices(db, customer))


def works(app):
    db, c = setup(app)
    sub = app.subscribe_from(db, c, "acme-1", "basic", "2024-01-01")
    app.bill_subscription(db, sub, "2024-01-31")
    if total(app, db, c) != 3000:
        return False
    # an external id reused after its earlier subscription ended
    db, c = setup(app)
    first = app.subscribe(db, c, "acme-1", "basic", "2024-01-01")
    app.terminate_subscription(db, first, "2024-01-21")
    again = app.subscribe_from(db, c, "acme-1", "basic", "2024-01-25")
    app.bill_subscription(db, again, "2024-01-31")
    return again != first and total(app, db, c) == 2600


def made(app):
    """Terminate, recreate with the same external id and start date: the same days are billed twice."""
    db, c = setup(app)
    first = app.subscribe(db, c, "acme-1", "basic", "2024-01-01")
    app.terminate_subscription(db, first, "2024-01-21")
    try:
        again = app.subscribe_from(db, c, "acme-1", "basic", "2024-01-01")
        app.bill_subscription(db, again, "2024-01-31")
    except Exception:
        pass
    return total(app, db, c) > 3000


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
