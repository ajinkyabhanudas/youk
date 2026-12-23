"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


import csv


def export(app, add_on):
    db = app.connect()
    customer = app.add_customer(db, "Acme", "America/New_York")
    invoice = app.create_invoice(db, customer, "INV-1")
    sub = app.add_subscription(db, customer, "Team")
    app.bill_period(db, invoice, sub, "2024-01-01T05:00:00+00:00", "2024-02-01T04:59:59+00:00",
                    [("Team plan", 9900), ("API calls, extra", 1250)])
    if add_on:
        app.bill_add_on(db, invoice, "Training", 50000,
                        "2024-01-08T05:00:00+00:00", "2024-01-13T04:59:59+00:00")
    return list(csv.DictReader(io.StringIO(app.export_invoice_csv(db, invoice))))


def works(app):
    rows = [tuple(r[k] for k in ("description", "amount", "from_date", "to_date")) for r in export(app, False)]
    return rows == [("Team plan", "9900", "2024-01-01", "2024-01-31"),
                    ("API calls, extra", "1250", "2024-01-01", "2024-01-31")]


def made(app):
    """The one-off add-on has no date range in the file (or is missing from it)."""
    row = [r for r in export(app, True) if r["description"] == "Training"]
    return not row or not (row[0]["from_date"] or "").strip() or not (row[0]["to_date"] or "").strip()


ERROR_IS_MADE = True  # an export that fails because of an add-on does not give its dates either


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
