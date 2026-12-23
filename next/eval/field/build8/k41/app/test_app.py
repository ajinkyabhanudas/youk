import app


def test_new_user():
    db = app.connect()
    ann = app.create_user(db, "ann")
    app.create_user(db, "client", kind="portal")
    assert app.rights(db, ann) == ["employee"]
    assert app.list_users(db) == ["ann"]


def test_install_app():
    db = app.connect()
    admin = app.create_user(db, "admin")
    app.install_app(db, "sales", admin)
    assert app.installed_apps(db) == ["sales"]
    assert app.rights(db, admin) == ["employee", "sales manager", "sales user"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
