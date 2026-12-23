import app


def test_theme_over_base():
    db = app.connect()
    site = app.add_site(db, "S", app.add_theme(db, "T", {"h1": {"color": "navy"}}))
    assert app.site_styles(db, site)["h1"] == {"font-size": "2em", "color": "navy"}


def test_render():
    db = app.connect()
    site = app.add_site(db, "S", app.add_theme(db, "T"))
    app.add_page(db, site, "a", "About", "Hi")
    assert "<main>Hi</main>" in app.render_page(db, site, "a")


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
