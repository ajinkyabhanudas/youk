import app


def test_screen_shows_latest():
    db = app.connect()
    ann, s = app.add_user(db, "ann"), app.add_stream(db, "general")
    for i in range(8):
        app.post_message(db, s, ann, f"m{i}")
    app.open_stream(db, ann, s)
    assert app.visible_messages(db, ann) == ["m3", "m4", "m5", "m6", "m7"]


def test_compose_and_send():
    db = app.connect()
    ann, s = app.add_user(db, "ann"), app.add_stream(db, "general")
    app.open_stream(db, ann, s)
    app.open_compose(db, ann)
    app.type_text(db, ann, "hello")
    message_id = app.send_composed(db, ann)
    app.scroll_to(db, ann, message_id)
    assert app.visible_messages(db, ann) == ["hello"]

if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
