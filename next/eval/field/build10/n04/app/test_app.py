import app


def event(number, kind):
    obj = {"id": "po_1", "amount": 1250, "currency": "eur"}
    return {"id": "evt_%d" % number, "type": kind, "data": {"object": obj}}


def test_paid_payout_is_posted():
    db = app.connect()
    message = app.handle_event(db, event(1, "payout.paid"))
    body = db.execute("SELECT body FROM messages WHERE id = ?", (message,)).fetchone()["body"]
    assert body == "Payout po_1 of 12.50 EUR was paid."


def test_repeated_event_is_ignored():
    db = app.connect()
    app.handle_event(db, event(1, "charge.failed"))
    assert app.handle_event(db, event(1, "charge.failed")) is None


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
