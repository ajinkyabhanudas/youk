import app


def test_block_order():
    db = app.connect()
    post = app.add_post(db, "Trip")
    app.add_block(db, post, "heading", "Day one")
    app.add_block(db, post, "paragraph", "We left early.")
    assert [b["type"] for b in app.blocks(db, post)] == ["heading", "paragraph"]


def test_selection_outline():
    db = app.connect()
    post = app.add_post(db, "Trip")
    block = app.add_block(db, post, "image")
    app.select_block(db, post, block)
    assert app.selection_outline(db, post) == {"block_id": block, "offset": 14}


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
