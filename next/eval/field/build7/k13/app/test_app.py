import app


def test_follow_rule():
    db = app.connect()
    ann = app.add_partner(db, "Ann")
    app.create_follow_rule(db, "Watch leads", "lead", [ann])
    lead = app.create_record(db, "lead", "Big deal")
    app.notify(db, lead, "discussion", "Hello")
    assert app.inbox(db, ann) == [{"type": "discussion", "body": "Hello"}]


def test_stage_rule():
    db = app.connect()
    app.create_stage_rule(db, "Qualify", "lead", "qualified")
    lead = app.create_record(db, "lead", "Big deal")
    assert db.execute("SELECT stage FROM records WHERE id = ?", (lead,)).fetchone()["stage"] == "qualified"


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            test()
    print("ok")
