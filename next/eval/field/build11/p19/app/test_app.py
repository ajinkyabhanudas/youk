import app


def test_recent_subjects():
    db = app.connect()
    s = app.add_stream(db, "dev")
    app.post_message(db, s, "ann", "release", "a")
    app.post_message(db, s, "ann", "lunch", "b")
    app.post_message(db, s, "bob", "release", "c")
    assert app.recent_subjects(db, s) == ["release", "lunch"]


def test_search():
    db = app.connect()
    s = app.add_stream(db, "dev")
    app.post_message(db, s, "ann", "release", "ship on friday")
    assert app.search(db, "friday")[0]["subject"] == "release"

if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
