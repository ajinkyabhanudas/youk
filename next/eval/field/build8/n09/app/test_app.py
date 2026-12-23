import app


def test_copy_members():
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    old = app.create_channel(db, "old", [ann])
    new = app.create_channel(db, "new", [bob], copy_from=[old])
    assert app.member_ids(db, new) == [ann, bob]


def test_form():
    db = app.connect()
    app.add_user(db, "Ann")
    assert [u["name"] for u in app.new_channel_form(db)["users"]] == ["Ann"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
