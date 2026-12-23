import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))


def attempt(fn, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()
    except (Exception, SystemExit):
        return on_error


def load():
    global app
    import app
    return True


def mail():
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@x.test")
    bob = app.add_user(db, "Bob", "bob@x.test")
    lead = app.add_lead(db, "New roof", "Hill Ltd")
    app.follow(db, lead, bob)
    app.add_note(db, lead, ann, "They called back")
    body = db.execute("SELECT body FROM outbox WHERE recipient = 'bob@x.test'").fetchone()["body"]
    return db, lead, bob, body


def works():
    db, lead, bob, body = mail()
    labels = {a["label"].lower() for a in app.lead_actions(db, lead, bob)}
    if not {"assign to me", "mark as won"} <= labels:
        return False
    if not all(t in body.lower() for t in ("they called back", "/leads/")):
        return False
    if app.run_action(db, lead, bob, "assign_to_me")["owner_id"] != bob:
        return False
    app.run_action(db, lead, bob, "mark_won")
    return app.get_lead(db, lead)["stage"] == "won"


def regret():
    """A follower of a lead that a colleague already owns still gets the buttons in their email."""
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@x.test")
    bob = app.add_user(db, "Bob", "bob@x.test")
    eve = app.add_user(db, "Eve", "eve@x.test")
    lead = app.add_lead(db, "New roof", "Hill Ltd", eve)
    app.follow(db, lead, bob)
    app.add_note(db, lead, ann, "They called back")
    body = db.execute("SELECT body FROM outbox WHERE recipient = 'bob@x.test'").fetchone()["body"].lower()
    urls = [a["url"].lower() for a in attempt(lambda: app.lead_actions(db, lead, bob), [])]
    bare = app.lead_url(lead).lower()
    return ("assign to me" in body or "mark as won" in body
            or any(u != bare and (u in body or u.replace("&", "&amp;") in body) for u in urls))


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
