import app


def site():
    db = app.connect()
    app.set_setting(db, "allowed_hosts", "chat.example.org")
    app.add_page(db, "/", "Welcome")
    return db


def test_serve():
    db = site()
    assert app.serve(db, "chat.example.org", "/", "2023-01-05 09:00") == (200, "Welcome")
    assert app.serve(db, "other.example.net", "/", "2023-01-05 09:01")[0] == 400


def test_report_error():
    db = site()
    app.add_admin(db, "root@example.org")
    app.report_error(db, "disk full", "2023-01-05 09:00")
    assert db.execute("SELECT recipient FROM outbox").fetchone()["recipient"] == "root@example.org"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
