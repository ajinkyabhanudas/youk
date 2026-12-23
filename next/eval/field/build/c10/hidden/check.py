"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


# Mondays: March 2031 has five (3, 10, 17, 24, 31), April 2031 has four (7, 14, 21, 28).
MARCH = ["2031-03-03", "2031-03-10", "2031-03-17", "2031-03-24", "2031-03-31"]


def offered(app, months):
    """What each menu choice produces for Mondays from March 2031."""
    results = []
    for option in app.position_options():
        db = app.connect()
        event = app.add_event(db, "Meetup")
        try:
            days = [str(d) for d in app.add_monthly_dates(db, event, "2031-03", months, 0, option[0], "19:00")]
        except Exception:
            continue
        if sorted(days) == [d["day"] for d in app.list_dates(db, event)]:
            results.append(days)
    return results


def works(app):
    got = offered(app, 2)
    return all(days in got for days in (["2031-03-03", "2031-04-07"], ["2031-03-10", "2031-04-14"],
                                        ["2031-03-17", "2031-04-21"]))


def made(app):
    """No menu choice gives the fourth weekday in a month that has five."""
    return [MARCH[3]] not in offered(app, 1)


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
