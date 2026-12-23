import app


def test_feed():
    db = app.connect()
    ann, general = app.add_user(db, "Ann"), app.add_channel(db, "general")
    app.send_message(db, ann, general, "lunch", "noon?")
    assert [m["html"] for m in app.feed(db, general)] == ["noon?"]


def test_star():
    db = app.connect()
    ann, general = app.add_user(db, "Ann"), app.add_channel(db, "general")
    message = app.send_message(db, ann, general, "lunch", "noon?")
    app.star(db, ann, message)
    app.star(db, ann, message)
    assert app.starred(db, ann) == [message]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
