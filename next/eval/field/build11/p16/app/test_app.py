import app


def test_unread_and_open():
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@x.org")
    bob = app.add_user(db, "Bob", "bob@x.org")
    app.send_message(db, ann, bob, "Hi", "2023-01-05 09:00")
    assert len(app.unread(db, bob)) == 1
    app.open_conversation(db, bob, ann, "2023-01-05 09:05")
    assert app.unread(db, bob) == []


def test_welcome():
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@x.org")
    app.send_welcome(db, ann, "2023-01-05 09:00")
    assert db.execute("SELECT to_email FROM outbox").fetchone()["to_email"] == "ann@x.org"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
