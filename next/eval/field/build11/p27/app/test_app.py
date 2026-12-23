import app


def test_register_sends_link():
    db = app.connect()
    token = app.register(db, "a@x.org", "2024-05-01 09:00")
    assert token in db.execute("SELECT body FROM emails").fetchone()["body"]
    assert not app.is_active(db, "a@x.org")


def test_settings():
    db = app.connect()
    app.set_setting(db, "min_password_length", 12)
    assert app.admin_settings(db)["min_password_length"] == 12

if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
