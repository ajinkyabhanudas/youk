import app


def test_originals():
    db = app.connect()
    paper = app.add_partner(db, "Paper Co")
    bill = app.add_entry(db, "vendor_bill", "B1", paper, "2023-01-05", 40)
    app.attach_original(db, bill, "b1.pdf", "Bill one")
    assert app.originals(db, bill) == [{"filename": "b1.pdf", "content": "Bill one"}]


def test_balance():
    db = app.connect()
    acme = app.add_partner(db, "Acme")
    invoice = app.add_entry(db, "customer_invoice", "I1", acme, "2023-01-05", 100)
    app.add_entry(db, "vendor_bill", "B1", acme, "2023-01-06", 30)
    app.register_payment(db, invoice, 50)
    assert app.balance(db, acme) == 20


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
