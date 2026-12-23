import app


def form(db):
    transfer = app.create_transfer(db, app.add_location(db, "North"), app.add_location(db, "South"))
    app.open_form(db, 1, transfer)
    return transfer


def test_add_item():
    db = app.connect()
    transfer = form(db)
    app.choose_variant(db, 1, app.add_variant(db, "MUG-1", "Mug"), 3)
    app.add_item(db, 1)
    assert app.items(db, transfer) == [("MUG-1", 3)]


def test_search():
    db = app.connect()
    form(db)
    app.add_variant(db, "MUG-1", "Mug")
    app.add_variant(db, "CAP-1", "Cap")
    assert [v["sku"] for v in app.search_variants(db, 1, "mu")] == ["MUG-1"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
