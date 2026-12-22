"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


def build(app, enabled, dates):
    """dates is a list of (seats, sold, allow_waiting_list); returns the calendar's (day, status) pairs."""
    db = app.connect()
    event = app.add_event(db, "Class", waiting_list_enabled=enabled)
    for i, (seats, sold, allow) in enumerate(dates):
        product = app.add_product(db, app.add_date(db, event, "2031-06-%02d" % (i + 1)), "Seat", 4500,
                                  seats, allow_waiting_list=allow)
        for n in range(sold):
            app.buy_ticket(db, product, "p%d@example.com" % n)
    return [(d["day"], d["status"]) for d in app.event_calendar(db, event)]


def works(app):
    return (build(app, True, [(2, 1, True), (2, 2, True)])
            == [("2031-06-01", "available"), ("2031-06-02", "waiting list")]
            and build(app, False, [(2, 0, True), (1, 1, True)])
            == [("2031-06-01", "available"), ("2031-06-02", "sold out")])


def made(app):
    """A sold-out date whose products take no waiting list is shown as offering one."""
    return build(app, True, [(1, 1, False)])[0][1] == "waiting list"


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
