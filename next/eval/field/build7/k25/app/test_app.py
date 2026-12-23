import app


def test_password_login():
    db = app.connect()
    app.create_user(db, "ann", "Ann", "s3cret")
    assert app.password_login(db, "ann", "wrong") is None
    assert app.current_user(db, app.password_login(db, "ann", "s3cret")) == "ann"


def test_my_projects():
    db = app.connect()
    ann = app.create_user(db, "ann", "Ann", "s3cret")
    app.add_member(db, app.add_project(db, "Website"), ann)
    app.add_project(db, "Other")
    assert app.my_projects(db, app.password_login(db, "ann", "s3cret")) == ["Website"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
