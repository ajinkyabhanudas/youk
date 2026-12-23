import app


def test_bookmark():
    db = app.connect()
    ann = app.add_user(db, "ann")
    app.bookmark(db, ann, app.create_post(db, ann, "Welcome"), "read later")
    row = app.my_bookmarks(db, ann)[0]
    assert (row["title"], row["note"]) == ("Welcome", "read later")


def test_preference():
    db = app.connect()
    ann = app.add_user(db, "ann")
    assert app.preference(db, ann, "theme", "light") == "light"
    app.set_preference(db, ann, "theme", "dark")
    assert app.preference(db, ann, "theme") == "dark"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
