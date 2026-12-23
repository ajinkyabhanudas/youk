import app


def test_checkout_lists_active_methods():
    db = app.connect()
    card = app.add_payment_method(db, "Card", "stripe")
    app.add_payment_method(db, "Check", "offline")
    app.save_payment_method(db, card, {"active": 0})
    assert app.checkout_options(db) == ["Check"]


def test_form_shows_current_values():
    db = app.connect()
    card = app.add_payment_method(db, "Card", "stripe")
    values = {f["name"]: f["value"] for f in app.payment_method_form(db, card)}
    assert values["name"] == "Card" and values["active"] == 1


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
