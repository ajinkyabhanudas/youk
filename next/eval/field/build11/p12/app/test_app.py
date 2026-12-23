import app


def shop():
    db = app.connect()
    event = app.add_event(db, "Conf")
    ticket = app.add_product(db, event, "Ticket", 50)
    order = app.add_order(db, event, "AB1", "a@x.org")
    app.add_position(db, order, ticket, "Ada")
    return db, event


def test_search_by_name():
    db, event = shop()
    assert [o["code"] for o in app.order_list(db, event, "ada")] == ["AB1"]


def test_menu():
    db, event = shop()
    assert ("Orders", "orders") in app.event_menu(db, event)


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
