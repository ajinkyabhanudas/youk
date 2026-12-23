import app


def test_topics_order():
    db = app.connect()
    c = app.create_channel(db, "dev")
    app.send(db, c, "a", "ann", "1")
    app.send(db, c, "b", "ann", "2")
    assert app.topics(db, c) == ["b", "a"]


def test_topic_view():
    db = app.connect()
    c = app.create_channel(db, "dev")
    app.send(db, c, "a", "ann", "1")
    app.send(db, c, "b", "ann", "2")
    app.open_view(db, 1, c, "a")
    assert app.visible_messages(db, 1) == ["1"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
