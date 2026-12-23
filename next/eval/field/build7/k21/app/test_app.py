import app


def test_events_page():
    db = app.connect()
    site = app.create_site(db, "Meetups")
    app.add_event(db, site, "Late", "2020-05-02", "Music", "BE")
    app.add_event(db, site, "Early", "2020-05-01", "Tech", "BE")
    page = app.events_page(db, site)
    assert page["title"] == "Meetups"
    assert [e["name"] for e in page["events"]] == ["Early", "Late"]


def test_seats_option():
    db = app.connect()
    site = app.create_site(db, "Meetups")
    event = app.add_event(db, site, "Talk", "2020-05-02", "Tech", "BE", seats=3)
    app.register(db, event, "a@x.org")
    assert app.events_page(db, site)["events"][0]["seats_left"] == 2
    app.customise(db, site, "seats", False)
    assert "seats_left" not in app.events_page(db, site)["events"][0]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
