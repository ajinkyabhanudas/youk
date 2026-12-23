import app


def test_list_shows_employee():
    db = app.connect()
    ann = app.add_employee(db, "Ann", "ann.png", "Sales")
    app.create_request(db, ann, "vacation", "2023-07-03", 5)
    row = app.request_list(db)[0]
    assert (row["employee"], row["picture"], row["state"]) == ("Ann", "ann.png", "to approve")


def test_days_left():
    db = app.connect()
    ann = app.add_employee(db, "Ann", "ann.png", "Sales", allowance=20)
    app.approve(db, app.create_request(db, ann, "vacation", "2023-07-03", 5))
    assert app.days_left(db, ann) == 15


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
