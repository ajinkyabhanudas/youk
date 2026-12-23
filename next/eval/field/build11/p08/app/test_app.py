import app


def test_push_posts_message():
    db = app.connect()
    ch = app.add_channel(db, "dev")
    app.handle_push(db, ch, {"repository": "web", "branch": "main", "user": "Ann", "commits": ["Fix"]})
    assert app.topics(db, ch) == ["web / main"]


def test_topic_messages():
    db = app.connect()
    ch = app.add_channel(db, "dev")
    ann = app.add_user(db, "Ann")
    app.send_message(db, ch, "lunch", ann, "Noon?")
    assert app.topic_messages(db, ch, "lunch") == ["Noon?"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
