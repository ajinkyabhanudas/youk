import app


def test_feed_shows_followed_posts_and_reposts():
    db = app.connect()
    me, ann, bo = (app.add_user(db, n) for n in ("Me", "Ann", "Bo"))
    app.follow(db, me, ann)
    post = app.publish(db, bo, "from bo")
    app.publish(db, ann, "from ann")
    app.repost(db, ann, post)
    assert app.home_feed(db, me) == ["from bo", "from ann"]


def test_block_stops_notifications():
    db = app.connect()
    me, ann = app.add_user(db, "Me"), app.add_user(db, "Ann")
    post = app.publish(db, me, "mine")
    app.block(db, me, ann)
    app.favourite(db, ann, post)
    assert app.notifications(db, me) == []


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
