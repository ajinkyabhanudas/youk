import app


def test_counts_after_post():
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    dev = app.add_stream(db, "dev")
    app.subscribe(db, ann, dev)
    app.subscribe(db, bo, dev)
    message = app.post_message(db, ann, dev, "hi")
    assert app.sidebar_counts(db, bo) == {"dev": 1}
    app.read_message(db, bo, message)
    assert app.badge_count(db, bo) == 0


def test_private_message_counts():
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    app.send_private(db, ann, bo, "psst")
    assert app.badge_count(db, bo) == 1


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
