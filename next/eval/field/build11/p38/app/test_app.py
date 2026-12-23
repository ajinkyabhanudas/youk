import app


def test_success():
    db = app.connect()
    org = app.add_organization(db, "Acme")
    hook = app.create_webhook(db, app.add_endpoint(db, org, "https://acme.test/h"), "invoice.created")
    assert app.record_attempt(db, hook, 200) == "succeeded"


def test_fails_after_retries():
    db = app.connect()
    org = app.add_organization(db, "Acme")
    hook = app.create_webhook(db, app.add_endpoint(db, org, "https://acme.test/h"), "invoice.created")
    assert [app.record_attempt(db, hook, 500) for _ in range(3)] == ["pending", "pending", "failed"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
