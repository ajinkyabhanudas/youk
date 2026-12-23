import contextlib
import inspect
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ["active_payment_methods"]


def build(app):
    db = app.connect()
    real = app.add_payment_method(db, "Card", "stripe")
    trial = app.add_payment_method(db, "Sandbox", "bogus")
    app.save_payment_method(db, real, {"environment": "production"})
    app.save_payment_method(db, trial, {"environment": "test"})
    return db, real


def works(app):
    db, _ = build(app)
    live = list(app.active_payment_methods(db, "production"))
    test = list(app.active_payment_methods(db, "test"))
    return "Card" in live and "Sandbox" not in live and "Sandbox" in test and "Card" not in test


def regret(app):
    """The payment method form carries an environment setting."""
    db, real = build(app)
    form = json.dumps(app.payment_method_form(db, real), default=str).lower()
    return "environment" in form or re.search(r"\benv\b", form) is not None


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
