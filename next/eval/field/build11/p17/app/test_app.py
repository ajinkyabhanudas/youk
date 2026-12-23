import app


def test_open_marks_read():
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    app.post_message(db, ann, "general", "lunch", "noon?")
    assert app.unread_count(db, bo) == 1
    assert app.open_conversation(db, bo, "general", "lunch") == ["noon?"]
    assert app.unread_count(db, bo) == 0


def test_draft():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    app.save_draft(db, ann, "general", "lunch", "no")
    assert app.draft(db, ann, "general", "lunch") == "no"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
