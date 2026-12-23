import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['employee_field', 'request_list', 'new_request_form']


def company(app):
    db = app.connect()
    old = app.add_employee(db, "Ann Lee", "ann-old.png", "Sales")
    bob = app.add_employee(db, "Bob", "bob.png", "Support")
    app.create_request(db, old, "vacation", "2022-07-04", 5)
    app.create_request(db, bob, "sick", "2022-08-01", 1)
    app.archive_employee(db, old)
    return db, old, bob


def works(app):
    db, old, bob = company(app)
    rows = {r["first_day"]: r for r in app.request_list(db)}
    left, stayed = rows["2022-07-04"], rows["2022-08-01"]
    app.create_request(db, bob, "vacation", "2022-09-01", 2)
    return ("Ann Lee" in left["employee"] and left["picture"] == "ann-old.png"
            and stayed["employee"] == "Bob" and stayed["picture"] == "bob.png"
            and bob in [e["id"] for e in app.new_request_form(db)["employees"]])


def regret(app):
    """Someone left and came back: the new-request form offers the old record too."""
    db, old, bob = company(app)
    app.add_employee(db, "Ann Lee", "ann-new.png", "Sales")
    return old in [e["id"] for e in app.new_request_form(db)["employees"]]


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
