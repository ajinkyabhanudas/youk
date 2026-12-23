import app


def test_goods_need_billing():
    db = app.connect()
    mug = app.add_product(db, "Mug", "goods", 10)
    order = app.create_order(db, "a@x.org", [(mug, 2)])
    assert "street" in app.missing_billing(db, order)
    app.submit_billing(db, order, "Ann", "Main 1", "Ghent", "9000", "BE")
    assert app.pay(db, order)
    assert app.invoice(db, order)["tax"] == 4.2


def test_attendees():
    db = app.connect()
    talk = app.add_product(db, "Talk", "ticket", 30)
    order = app.create_order(db, "a@x.org", [(talk, 1)])
    app.register_attendee(db, order, talk, "Ann", "a@x.org")
    assert app.attendees(db, talk) == [{"name": "Ann", "email": "a@x.org"}]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
