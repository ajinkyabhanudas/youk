import app


def test_topic_posts():
    db = app.connect()
    ann = app.add_user(db, "ann")
    topic = app.create_topic(db, "Gardening")
    app.create_post(db, topic, ann, "Tomatoes are up", "2024-05-01")
    assert [p["raw"] for p in app.topic_posts(db, topic)] == ["Tomatoes are up"]


def test_digest():
    db = app.connect()
    ann = app.add_user(db, "ann")
    app.create_post(db, app.create_topic(db, "Gardening"), ann, "Tomatoes are up", "2024-05-01")
    app.send_digest(db, ann, "2024-04-28", "2024-05-05")
    body = db.execute("SELECT body FROM messages").fetchone()["body"]
    assert "Gardening" in body and "Tomatoes" in body

if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
