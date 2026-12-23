import app


def test_timeline():
    db = app.connect()
    ann = app.add_user(db, "Ann")
    room = app.create_room(db, "General", [ann])
    app.send_message(db, room, ann, "Hello")
    assert app.timeline(db, room) == [("Ann", "Hello")]


def test_appearance():
    db = app.connect()
    client = app.connect_client(db, app.add_user(db, "Ann"), color_scheme="dark", locale="fr")
    assert app.appearance(db, client) == {"theme": "dark", "locale": "fr", "time_format": "24h"}


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
