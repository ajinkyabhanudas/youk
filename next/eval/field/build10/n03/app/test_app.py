import app


def test_member_panels():
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@example.com")
    panels = app.settings_panels(db, ann)
    assert "users" in panels["shown"] and "permissions" in panels["more"]


def test_users_panel():
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@example.com")
    app.deactivate_user(db, app.add_user(db, "Bob", "bob@example.com"))
    assert app.active_users(db, ann) == ["Ann"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
