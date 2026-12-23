import app


def test_cart_total():
    db = app.connect()
    mug = app.add_variant(db, "Mug", 8, 10)
    order = app.create_order(db, "a@x.org")
    app.cart_add_item(db, order, mug, 2)
    assert db.execute("SELECT total FROM orders").fetchone()["total"] == 16


def test_shipments_page():
    db = app.connect()
    mug = app.add_variant(db, "Mug", 8, 10)
    order = app.create_order(db, "a@x.org")
    app.cart_add_item(db, order, mug, 2)
    app.create_shipment(db, order)
    assert app.shipments_page(db, order)[0]["items"] == {"Mug": 2}


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
