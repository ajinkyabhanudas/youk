import app


def test_draft_is_private():
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    post = app.create_article(db, ann, "Hello", "Hi")
    assert app.article_page(db, post, bo) is None
    assert app.article_page(db, post, ann)["title"] == "Hello"


def test_reactions():
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    post = app.create_article(db, ann, "Hello", "Hi")
    app.publish(db, post)
    app.react(db, post, bo)
    app.react(db, post, bo)
    assert app.article_page(db, post)["likes"] == 1


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
