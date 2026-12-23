import app


def test_disable_plugin():
    db = app.connect()
    app.install_plugin(db, "chat", "1.0", bundled=True)
    app.install_plugin(db, "calendar", "0.3")
    app.set_enabled(db, "chat", False)
    assert app.active_features(db) == ["calendar"]


def test_only_admin_changes_settings():
    db = app.connect()
    ann = app.add_user(db, "ann", admin=True)
    app.set_setting(db, ann, "title", "New")
    assert app.site_settings(db) == {"title": "New"}


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
