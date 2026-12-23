import app


def test_reader_gets_translation():
    db = app.connect()
    ann, bo = app.add_user(db, "Ann", "de"), app.add_user(db, "Bo", "en")
    topic = app.add_topic(db, "Hi")
    post = app.add_post(db, topic, ann, "Hallo", "de")
    app.add_translation(db, post, "en", "Hello")
    assert app.read_topic(db, topic, bo) == ["Hello"]
    assert app.read_topic(db, topic, ann) == ["Hallo"]


def test_set_language():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    post = app.add_post(db, app.add_topic(db, "Hi"), ann, "Hallo")
    app.set_language(db, post, "de")
    assert db.execute("SELECT language FROM posts").fetchone()["language"] == "de"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
