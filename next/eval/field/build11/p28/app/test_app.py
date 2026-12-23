import app


def test_leave_balance():
    db = app.connect()
    ann = app.add_employee(db, "Ann")
    app.allocate_leave(db, ann, 10)
    app.mark_attendance(db, ann, "2026-03-02", "On Leave")
    assert app.leave_balances(db) == [{"name": "Ann", "balance": 9}]


def test_day_sheet():
    db = app.connect()
    ann = app.add_employee(db, "Ann")
    app.mark_attendance(db, ann, "2026-03-02")
    assert app.day_sheet(db, "2026-03-02") == [{"name": "Ann", "status": "Present"}]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
