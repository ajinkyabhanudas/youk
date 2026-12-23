import app


def test_move_block():
    db = app.connect()
    group = app.add_block(db, "group")
    first = app.add_block(db, "paragraph", group, "one")
    second = app.add_block(db, "paragraph", group, "two")
    app.move_block(db, second, 0)
    assert [b["id"] for b in app.children(db, group)] == [second, first]


def test_tabs():
    db = app.connect()
    assert app.settings_tabs(db, app.add_block(db, "paragraph")) == ["settings", "styles"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
