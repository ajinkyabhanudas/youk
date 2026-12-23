import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['attendance_sheet']


def company(app):
    db = app.connect()
    ann = app.add_employee(db, "Ann")
    zed = app.add_employee(db, "Zed")
    app.mark_attendance(db, ann, "2026-03-02")
    app.mark_attendance(db, ann, "2026-03-03", "Absent")
    app.mark_attendance(db, ann, "2026-04-01")
    app.mark_attendance(db, zed, "2026-03-02")
    app.set_status(db, zed, "Left", "2026-03-20")
    return db


def names(rows):
    return [r["name"] for r in rows]


def works(app):
    db = company(app)
    active = app.attendance_sheet(db, "2026-03", status="Active")
    left = app.attendance_sheet(db, "2026-03", status="Left")
    opened = app.attendance_sheet(db, "2026-03")
    ann = [r for r in opened if r["name"] == "Ann"][0]
    return names(active) == ["Ann"] and names(left) == ["Zed"] and (ann["present"], ann["absent"]) == (1, 1)


def regret(app):
    """Opening the report leaves out someone with another status who worked that month."""
    return "Zed" not in names(app.attendance_sheet(company(app), "2026-03"))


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
