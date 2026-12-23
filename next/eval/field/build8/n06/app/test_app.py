import app


def test_suggest_people():
    db = app.connect()
    app.add_user(db, "Ann Lee")
    app.add_user(db, "Bob")
    assert app.suggest_people(db, "le") == ["Ann Lee"]


def test_private_channels_are_hidden():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    app.add_channel(db, "general")
    app.add_channel(db, "board", private=True)
    assert [c["name"] for c in app.visible_channels(db, ann)] == ["general"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
