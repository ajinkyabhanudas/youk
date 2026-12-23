import app


def chat():
    db = app.connect()
    ann = app.add_user(db, "ann")
    ids = [app.send(db, c, ann, t) for c, t in (("lunch", "noon?"), ("release", "tag it"), ("lunch", "yes"))]
    return db, ann, ids


def test_main_list():
    db, ann, ids = chat()
    app.select_in_main(db, ann, ids[1])
    assert [m["markers"] for m in app.main_list(db, ann)] == [[], ["selected"], []]
    assert app.unread_count(db, ann) == 2


def test_filtered_list():
    db, ann, _ = chat()
    assert [m["text"] for m in app.filtered_list(db, ann, "lunch")] == ["noon?", "yes"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
