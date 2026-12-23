import app


def test_render():
    db = app.connect()
    page = app.add_page(db, "Home")
    app.add_block(db, page, "heading", "Hi")
    app.add_block(db, page, "paragraph", "Welcome")
    assert app.render_page(db, page) == "Hi\nWelcome"


def test_convert_classic():
    db = app.connect()
    page = app.add_page(db, "Old")
    block = app.add_block(db, page, "classic", "one\n\ntwo")
    assert len(app.convert_to_blocks(db, block)) == 2


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
