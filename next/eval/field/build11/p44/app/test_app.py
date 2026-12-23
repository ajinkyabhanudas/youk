import app


def test_not_found_is_translated():
    db = app.connect()
    ann = app.add_user(db, app.add_org(db, "Acme", "de"), "Ann", "ann@x.org")
    assert "Seite nicht gefunden" in app.not_found_page(db, ann)


def test_log_error():
    db = app.connect()
    app.log_error(db, 1, "/x", "boom")
    assert db.execute("SELECT detail FROM error_log").fetchone()["detail"] == "boom"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
