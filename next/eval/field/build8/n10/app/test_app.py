import app


def test_admin_saves_setting():
    db = app.connect()
    ann = app.add_user(db, "Ann", "admin")
    app.save_setting(db, ann, "organization profile", "name", "Acme Ltd")
    assert app.open_tab(db, ann, "organization profile")["values"]["name"] == "Acme Ltd"


def test_member_cannot_save():
    db = app.connect()
    bob = app.add_user(db, "Bob")
    try:
        app.save_setting(db, bob, "organization profile", "name", "Bob Inc")
        assert False
    except PermissionError:
        pass


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
