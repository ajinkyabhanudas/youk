import app


def test_issue():
    db = app.connect()
    app.add_repository(db, "web")
    app.handle_issue(db, {"repo": "web", "sender": "ann", "action": "opened",
                          "issue": {"number": 4, "title": "Broken link"}})
    assert app.messages(db)[0]["body"] == "ann opened issue #4: Broken link"


def test_unknown_repository():
    db = app.connect()
    assert app.handle_release(db, {"repo": "x", "sender": "ann", "tag": "v1"}) is None


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
