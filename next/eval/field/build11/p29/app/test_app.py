import app


def test_follow_a_topic():
    db = app.connect()
    ann = app.add_user(db, "Ann", "2023-02-01")
    app.set_topic_policy(db, ann, "dev", "build", "follow")
    assert app.topic_policy(db, ann, "dev", "build") == "follow"


def test_dismissed_banner_stays_away():
    db = app.connect()
    ann = app.add_user(db, "Ann", "2023-02-01", True)
    app.dismiss_banner(db, ann, "notifications")
    app.dismiss_banner(db, ann, "avatar")
    assert app.account_banners(db, ann) == []


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
