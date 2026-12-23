import app


def test_log_in():
    db = app.connect()
    ann = app.add_user(db, "ann")
    token = app.log_in(db, ann, "laptop")
    assert app.current_user(db, token) == ann
    assert app.devices(db, ann) == ["laptop"]


def test_post():
    db = app.connect()
    token = app.log_in(db, app.add_user(db, "ann"), "laptop")
    assert app.create_post(db, token, "Hello everyone") == 1


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
