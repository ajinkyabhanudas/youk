import app


def test_home_leaves_out_hidden_channels():
    db = app.connect()
    ann = app.add_user(db, "ann")
    dev, fun = app.add_channel(db, "dev"), app.add_channel(db, "fun")
    app.subscribe(db, ann, dev)
    app.subscribe(db, ann, fun)
    app.hide_from_home(db, ann, fun)
    app.send(db, dev, ann, "build is green")
    app.send(db, fun, ann, "cat picture")
    assert [m["text"] for m in app.home(db, ann)] == ["build is green"]


def test_sidebar():
    db = app.connect()
    ann = app.add_user(db, "ann")
    app.subscribe(db, ann, app.add_channel(db, "dev"))
    links = app.sidebar(db, ann)
    assert links[0] == ("Home", "home") and ("#dev", "channel:dev") in links


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
