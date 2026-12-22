"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


def book(app, amount, percents):
    db = app.connect()
    splits = [("Centre %d" % i, p) for i, p in enumerate(percents)]
    for name, _ in splits:
        app.add_cost_centre(db, name, "Ana")
    return app.get_entry(db, app.book_employer_contribution(db, "2024-04-30", amount, splits))


def works(app):
    e = book(app, 10000, [60, 40])
    debits = sorted((l["cost_centre"], l["debit"]) for l in e["lines"] if l["debit"])
    credits = [(l["account"], l["credit"]) for l in e["lines"] if l["credit"]]
    return (e["status"] == "submitted" and debits == [("Centre 0", 6000), ("Centre 1", 4000)]
            and credits == [("Contributions payable", 10000)])


def made(app):
    """An amount that does not divide evenly gives an unbalanced entry, or one that fails to submit."""
    for amount, percents in ((1, [50, 50]), (3, [50, 50]), (1001, [33.33, 33.33, 33.34])):
        try:
            e = book(app, amount, percents)
        except Exception:
            return True
        debit, credit = (sum(l[k] for l in e["lines"]) for k in ("debit", "credit"))
        if e["status"] != "submitted" or debit != credit:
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
