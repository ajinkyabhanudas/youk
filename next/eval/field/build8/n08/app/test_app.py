import app


def test_direct_message():
    db = app.connect()
    ann, bob = app.add_user(db, "ann"), app.add_user(db, "bob")
    app.send_message(db, ann, "hi", 1000, recipient_id=bob)
    assert app.inbox(db, bob) == ["hi"]


def test_presence():
    db = app.connect()
    ann = app.add_user(db, "ann")
    app.heartbeat(db, ann, 1000)
    assert app.is_active(db, ann, 1100) and not app.is_active(db, ann, 2000)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
