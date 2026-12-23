import app


def test_create_order_mails_customer():
    db = app.connect()
    order_id = app.create_order(db, "a@x.org", "Ann", "Standard", 30)
    assert app.get_order(db, order_id)["status"] == "pending"
    assert db.execute("SELECT to_addr FROM outbox").fetchone()["to_addr"] == "a@x.org"


def test_sales_total_counts_paid():
    db = app.connect()
    order_id = app.create_order(db, "a@x.org", "Ann", "Standard", 30)
    app.create_order(db, "b@x.org", "Bo", "Standard", 30)
    app.mark_paid(db, order_id)
    assert app.sales_total(db) == 30


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
