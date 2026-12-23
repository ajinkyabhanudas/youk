import app


def test_menu():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    assert app.choose_menu(db, ann, "Help") == "help"
    assert "Organization settings" not in app.main_menu(db, ann)


def test_ways_back():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    app.go(db, ann, "settings")
    assert app.press_escape(db, ann) == "messages"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
