import app


def test_mention_notifies():
    db = app.connect()
    bob = app.add_user(db, "Bob Ray", "bob")
    app.send_message(db, "Ann Lee", "general", "hi", "@**Bob Ray** look")
    assert app.inbox(db, bob) == ["@**Bob Ray** look"]


def test_push_is_posted():
    db = app.connect()
    message = app.post_push(db, "web", "main", "ann", ["fix typo"])
    row = db.execute("SELECT * FROM messages WHERE id = ?", (message,)).fetchone()
    assert row["stream"] == "commits" and "fix typo" in row["content"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
