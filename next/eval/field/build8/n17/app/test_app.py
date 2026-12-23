import app


def test_author_sees_history():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    post = app.create_post(db, ann, "one")
    app.edit_post(db, post, "two")
    assert app.post_history(db, ann, post) == ["one"]


def test_private_by_default():
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    post = app.create_post(db, ann, "one")
    assert app.post_history(db, bob, post) is None


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
