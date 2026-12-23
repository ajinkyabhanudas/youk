import app


def test_windows():
    db = app.connect()
    app.publish_build(db, "windows", "x86", "1.0", "win-x86.exe")
    app.publish_build(db, "windows", "arm", "1.0", "win-arm.exe")
    page = app.download_page(db, {"os": "windows", "cpu": "x86"})
    assert page == {"button": "win-x86.exe", "links": ["win-arm.exe"]}


def test_visits():
    db = app.connect()
    app.download_page(db, {"os": "linux", "cpu": "x86"})
    assert app.visit_counts(db) == {"linux": 1}


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
