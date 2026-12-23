import app


def test_title_counts_more():
    db = app.connect()
    a = app.create_topic(db, "Other", "apple", "2023-01-01")
    b = app.create_topic(db, "Apple", "text", "2023-01-02")
    assert app.search_page(db, 1, "apple")["results"] == [b, a]


def test_preference():
    db = app.connect()
    app.set_preference(db, 1, "theme", "dark")
    assert app.preference(db, 1, "theme") == "dark"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
