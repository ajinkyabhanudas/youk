import app


def test_topics():
    db = app.connect()
    site = app.create_site(db, "Birds")
    app.add_topic(db, site, "Owls")
    assert app.topic_titles(db, site) == ["Owls"]


def test_accent():
    db = app.connect()
    site = app.create_site(db, "Birds")
    app.set_accent(db, site, "#ff0000")
    assert "#ff0000" in app.stylesheet(db, site)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
