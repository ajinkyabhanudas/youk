import app


def test_send_invoice():
    db = app.connect()
    ann = app.add_customer(db, "Ann", "ann@x.org")
    invoice = app.create_invoice(db, "INV-1", ann, 50)
    assert app.send_invoice(db, invoice)["files"] == ["INV-1.pdf"]
    assert app.outbox(db) == [{"email": "ann@x.org", "files": ["INV-1.pdf"]}]
    assert app.open_total(db) == 0


def test_no_email():
    db = app.connect()
    invoice = app.create_invoice(db, "INV-1", app.add_customer(db, "Ann", ""), 50)
    assert app.send_invoice(db, invoice)["errors"]
    assert app.outbox(db) == []


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
