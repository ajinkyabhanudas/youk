import app


def test_incoming_call():
    db = app.connect()
    acme = app.add_account(db, "Acme")
    app.add_agent(db, acme, "ann")
    assert app.incoming_call(db, acme, "+100") is None
    app.set_feature(db, acme, "voice", True)
    assert app.incoming_call(db, acme, "+100") == 1
    assert db.execute("SELECT COUNT(*) FROM browser_alerts").fetchone()[0] == 1


def test_chat_push():
    db = app.connect()
    ann = app.add_agent(db, app.add_account(db, "Acme"), "ann", "tok-a")
    app.assign_chat(db, ann, "Zed")
    assert db.execute("SELECT text FROM push_messages").fetchone()[0] == "New chat from Zed"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
