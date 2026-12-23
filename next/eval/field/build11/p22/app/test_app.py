import app


def test_theme_palette_applies():
    db = app.connect()
    light = app.add_palette(db, "Light", "#fff")
    app.add_theme(db, "Base", light, active=True)
    assert app.effective_palette(db, app.add_user(db, "Ann")) == "Light"


def test_changing_theme_palette():
    db = app.connect()
    light = app.add_palette(db, "Light", "#fff")
    dark = app.add_palette(db, "Dark", "#000")
    theme = app.add_theme(db, "Base", light, active=True)
    ann = app.add_user(db, "Ann")
    app.set_theme_palette(db, theme, dark)
    assert app.effective_palette(db, ann) == "Dark"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
