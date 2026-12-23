import app


def chat():
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    general = app.add_channel(db, "general")
    app.subscribe(db, ann, general)
    app.send(db, general, "lunch", bob, "noon?")
    return db, ann, general


def test_sidebar_open_channel():
    db, ann, general = chat()
    assert [r["text"] for r in app.sidebar(db, ann, general)] == ["#general", "lunch"]


def test_unread():
    db, ann, general = chat()
    assert app.unread(db, ann, general) == 1


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
