import app


def test_topics():
    db = app.connect()
    general = app.add_channel(db, "general")
    ann = app.add_person(db, "Ann", "ann@x.org")
    app.send_message(db, general, ann, "lunch", "noon?")
    app.send_message(db, general, ann, "release", "today")
    assert app.topics_in(db, general) == ["release", "lunch"]


def test_search_messages():
    db = app.connect()
    general = app.add_channel(db, "general")
    ann = app.add_person(db, "Ann", "ann@x.org")
    app.send_message(db, general, ann, "lunch", "noon works")
    assert app.search_messages(db, "noon") == ["noon works"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
