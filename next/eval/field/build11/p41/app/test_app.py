import app


def test_muting_stops_notifications():
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    general = app.add_channel(db, "general")
    app.subscribe(db, bo, general)
    app.mute_topic(db, bo, general, "lunch")
    app.send_message(db, ann, general, "lunch", "noon?")
    assert db.execute("SELECT COUNT(*) n FROM notifications").fetchone()["n"] == 0


def test_private_channel():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    board = app.add_channel(db, "board", private=True)
    assert app.topic_messages(db, ann, board, "plans") == []


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
