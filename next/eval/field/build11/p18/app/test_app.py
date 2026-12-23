import app


def test_invite_sends_mail():
    db = app.connect()
    ann = app.add_member(db, "Ann")
    assert app.invite_by_email(db, ann, "b@x.org")
    assert db.execute("SELECT to_addr FROM outbox").fetchone()["to_addr"] == "b@x.org"


def test_settings_page_shows_saved_value():
    db = app.connect()
    app.set_setting(db, "site_title", "Gardeners")
    assert {"name": "site_title", "value": "Gardeners"} in app.settings_page(db)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
