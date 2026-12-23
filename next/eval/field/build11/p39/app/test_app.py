import app


def test_balance():
    db = app.connect()
    ann, annual = app.add_employee(db, "Ann"), app.add_leave_type(db, "Annual")
    app.allocate(db, ann, annual, 20, "2023-01-01")
    app.approve(db, app.apply_leave(db, ann, annual, 3, "2023-02-01"))
    assert app.balance(db, ann, annual, "2023-12-31") == 17


def test_open_application_does_not_count():
    db = app.connect()
    ann, annual = app.add_employee(db, "Ann"), app.add_leave_type(db, "Annual")
    app.allocate(db, ann, annual, 20, "2023-01-01")
    app.apply_leave(db, ann, annual, 3, "2023-02-01")
    assert app.balance(db, ann, annual, "2023-12-31") == 20


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
