import app


def test_sign_in():
    db = app.connect()
    app.add_user(db, "ann", "s3cret-pass")
    assert app.sign_in(db, "ann", "s3cret-pass")
    assert not app.sign_in(db, "ann", "nope")


def test_security_page():
    db = app.connect()
    ann = app.add_user(db, "ann")
    assert app.security_page(db, ann)[0]["id"] == "set-password"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
