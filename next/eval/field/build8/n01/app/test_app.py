import app


def test_chunks():
    db = app.connect()
    topic = app.create_topic(db, "Hello")
    for i in range(25):
        app.reply(db, topic, "ann", "post %d" % i)
    assert len(app.load_chunk(db, topic)) == 20
    assert len(app.load_chunk(db, topic, after=20)) == 5


def test_slash_opens_search():
    db = app.connect()
    assert app.press_key(db, {"name": "latest"}, "/") == {"action": "open_search", "topic_id": None}


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
