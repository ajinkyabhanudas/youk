import app


def test_exact_name_becomes_pill():
    db = app.connect()
    app.add_user(db, "Alice Moore", "alice@x.org")
    field = app.new_field(db)
    assert app.add_entry(db, field, "alice moore", "enter") == ""
    assert app.pills(db, field) == ["Alice Moore"]


def test_suggestions():
    db = app.connect()
    app.add_user(db, "Alice Moore", "alice@x.org")
    app.add_user(db, "Bob Stone", "bob@x.org")
    assert app.suggestions(db, "mo") == ["Alice Moore"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
