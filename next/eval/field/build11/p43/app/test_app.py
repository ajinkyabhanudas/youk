import app


def test_health_checks():
    db = app.connect()
    app.record_job(db, "mail", failed=True)
    assert [r["color"] for r in app.health_checks(db)] == ["red", "red"]


def test_settings():
    db = app.connect()
    app.set_setting(db, "contact_email", "admin@x.org")
    assert app.get_setting(db, "contact_email") == "admin@x.org"

if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
