import app


def test_my_channels():
    db = app.connect()
    ann = app.add_user(db, "ann")
    for name in ("design", "ops"):
        app.join_channel(db, app.create_channel(db, name), ann)
    assert app.my_channels(db, ann) == ["design", "ops"]


def test_archive():
    db = app.connect()
    ann = app.add_user(db, "ann")
    channel = app.create_channel(db, "old-launch")
    app.join_channel(db, channel, ann)
    app.archive_channel(db, channel, "2024-05-01")
    assert app.my_channels(db, ann) == []

if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
