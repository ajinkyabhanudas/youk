import app


def test_private_message():
    db = app.connect()
    ann, bob = app.add_user(db, "ann"), app.add_user(db, "bob")
    app.send_private_message(db, ann, bob, "Hi", "Are you there?")
    assert app.inbox(db, bob)[-1]["title"] == "Hi"


def test_site_name():
    db = app.connect()
    app.change_setting(db, "site_name", "Gardeners")
    assert app.setting(db, "site_name") == "Gardeners"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
