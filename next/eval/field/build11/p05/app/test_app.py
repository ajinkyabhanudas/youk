import app


def test_muted_topic_not_counted():
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    app.send_message(db, ann, "dev", "build", "red again")
    app.set_topic_mute(db, bob, "dev", "build")
    assert app.unread_count(db, bob) == 0


def test_own_message_can_be_edited():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    message = app.send_message(db, ann, "dev", "build", "hi")
    assert "edit" in app.message_menu(db, ann, message)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
