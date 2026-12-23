import app


def test_posts_by_tag():
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@x.org")
    app.add_post(db, "Hello", "Hi", ann, ["news"])
    app.add_post(db, "Later", "...", ann, ["news"], status="draft")
    assert app.posts_by_tag(db, "news") == ["Hello"]


def test_import():
    db = app.connect()
    counts = app.import_site(db, '{"users": [{"id": 1, "name": "Ann", "email": "ann@x.org"}]}')
    assert counts["users"] == 1
    assert db.execute("SELECT name FROM users").fetchone()["name"] == "Ann"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
