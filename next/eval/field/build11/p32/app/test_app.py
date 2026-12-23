import app


def test_private_channel_hidden_from_outsiders():
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    ch = app.create_channel(db, ann, "plans", private=True)
    app.post_message(db, ann, ch, "secret")
    assert app.read_messages(db, bob, ch) == []


def test_member_can_add_and_person_can_leave():
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    ch = app.create_channel(db, ann, "plans", private=True)
    assert app.add_to_channel(db, ann, ch, bob)
    app.leave_channel(db, bob, ch)
    assert not app.is_member(db, ch, bob)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
