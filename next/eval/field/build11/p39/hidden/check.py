import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

NEEDS = ['leave_balance_report']

FIGURES = ("opening", "allocated", "taken", "expired", "closing")


def report(app):
    db = app.connect()
    ann, bob = app.add_employee(db, "Ann"), app.add_employee(db, "Bob")
    app.add_employee(db, "New")
    gone = app.add_employee(db, "Gone")
    annual, sick = app.add_leave_type(db, "Annual"), app.add_leave_type(db, "Sick")
    app.add_leave_type(db, "Parental")
    app.allocate(db, ann, annual, 20, "2022-01-01")
    app.approve(db, app.apply_leave(db, ann, annual, 5, "2022-06-01"))
    app.expire(db, ann, annual, 2, "2023-03-31")
    app.allocate(db, ann, annual, 10, "2023-01-01")
    app.approve(db, app.apply_leave(db, ann, annual, 4, "2023-12-31"))
    app.apply_leave(db, ann, annual, 1, "2023-05-01")
    app.allocate(db, bob, sick, 7, "2023-01-01")
    app.allocate(db, gone, annual, 9, "2023-01-01")
    app.deactivate_employee(db, gone)
    return app.leave_balance_report(db, "2023-01-01", "2023-12-31")


def works(app):
    rows = report(app)
    got = {(r["employee"], r["leave_type"]): tuple(r[k] for k in FIGURES) for r in rows}
    return (got[("Ann", "Annual")] == (15, 10, 4, 2, 19) and got[("Bob", "Sick")] == (0, 7, 0, 0, 7)
            and not any(e == "Gone" for e, _ in got) and len(got) == len(rows))


def regret(app):
    """Rows in which there is nothing to see."""
    return any(not any(r[k] for k in FIGURES) for r in report(app))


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
