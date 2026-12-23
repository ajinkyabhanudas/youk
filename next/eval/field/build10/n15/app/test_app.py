import app


def test_owner():
    db = app.connect()
    org = app.create_organization(db, "Acme", "Ann")
    row = db.execute("SELECT name, role FROM users WHERE org_id = ?", (org,)).fetchone()
    assert (row["name"], row["role"]) == ("Ann", "owner")


def test_topics():
    db = app.connect()
    org = app.create_organization(db, "Acme", "Ann")
    c = app.create_channel(db, org, "random")
    app.send(db, c, "hi", "Ann", "hello")
    assert app.topics(db, c) == ["hi"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
