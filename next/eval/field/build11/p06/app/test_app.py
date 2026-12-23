import app


def test_post_message():
    db = app.connect()
    assert app.post_message(db, 1, 1, "hi") == 1


def test_check_health():
    db = app.connect()
    app.install_plugin(db, "jira")
    app.report_state(db, "jira", "failed")
    assert app.check_health(db) == ["jira"]


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
