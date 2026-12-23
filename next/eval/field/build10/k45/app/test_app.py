import app


def test_posting():
    db = app.connect()
    ann = app.join(db, "ann", "2024-01-01")
    topic = app.add_topic(db, "Welcome")
    app.add_post(db, topic, ann, "Hello all", "2024-01-02")
    assert app.member_list(db) == ["ann"]
    assert db.execute("SELECT last_seen FROM members").fetchone()["last_seen"] == "2024-01-02"


def test_close_old_topics():
    db = app.connect()
    ann = app.join(db, "ann", "2024-01-01")
    app.add_post(db, app.add_topic(db, "Welcome"), ann, "Hello all", "2024-01-02")
    assert app.daily_jobs(db, "2024-06-01")["closed_topics"] == 0
    assert app.daily_jobs(db, "2025-06-01")["closed_topics"] == 1


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
