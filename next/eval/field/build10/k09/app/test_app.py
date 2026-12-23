import app


def test_send_to_list():
    db = app.connect()
    news = app.add_list(db, "News")
    app.add_contact(db, "a@x.org", [news])
    app.add_contact(db, "b@x.org")
    saved = app.save_mailing(db, "Hi", "Text", "lists", [news])
    assert app.send_mailing(db, saved["id"]) == 1


def test_subject_required():
    db = app.connect()
    assert "subject" in app.save_mailing(db, "", "Text", "all_contacts")["errors"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
