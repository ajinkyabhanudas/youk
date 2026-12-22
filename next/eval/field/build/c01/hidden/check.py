"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


def setup(app):
    db = app.connect()
    emp = app.add_employee(db, "Ana", "Sales")
    return db, emp, app.pay_advance(db, emp, "Trip", 50000, "2024-03-01")


def claim(app, db, emp, adv, amount, approve=None):
    c = app.create_claim(db, emp, "Hotel", amount, adv)
    app.submit_claim(db, c)
    if approve is not None:
        app.review_claim(db, c, approve)
    return c


def works(app):
    db, emp, adv = setup(app)
    before = app.advance_usage(db, adv)["claimed"]
    claim(app, db, emp, adv, 12000, True)
    claim(app, db, emp, adv, 3000, True)
    claim(app, db, emp, None, 700, True)
    u = app.advance_usage(db, adv)
    return before == 0 and (u["amount"], u["claimed"], u["remaining"]) == (50000, 15000, 35000)


def made(app):
    """Claims that are pending, rejected, or cancelled after approval count as used."""
    for kind in ("pending", "rejected", "cancelled"):
        db, emp, adv = setup(app)
        claim(app, db, emp, adv, 12000, True)
        c = claim(app, db, emp, adv, 3000, {"pending": None, "rejected": False, "cancelled": True}[kind])
        if kind == "cancelled":
            app.advance_usage(db, adv)
            app.cancel_claim(db, c)
        if app.advance_usage(db, adv)["claimed"] > 12000:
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
