import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['notify_failed_webhook']


def fail(app, db, endpoint, now):
    hook = app.create_webhook(db, endpoint, "invoice.created")
    for _ in range(app.MAX_ATTEMPTS):
        app.record_attempt(db, hook, 500)
    app.notify_failed_webhook(db, hook, now)


def mails(db):
    return db.execute("SELECT * FROM emails").fetchall()


def live(app, db, org):
    endpoint = app.add_endpoint(db, org, "https://hooks.acme.example/billing")
    hook = app.create_webhook(db, endpoint, "invoice.created")
    app.record_attempt(db, hook, 200)
    return endpoint


def works(app):
    db = app.connect()
    org = app.add_organization(db, "Acme Gmbh")
    other = app.add_organization(db, "Other")
    app.add_member(db, org, "a@x.org", "admin")
    app.add_member(db, org, "b@x.org", "admin")
    app.add_member(db, org, "c@x.org")
    app.add_member(db, other, "d@x.org", "admin")
    fail(app, db, live(app, db, org), 1000000.0)
    return sorted(m["recipient"] for m in mails(db)) == ["a@x.org", "b@x.org"]


def regret(app):
    """Admins are mailed about a test endpoint, or cannot tell which one the mail means."""
    db = app.connect()
    org = app.add_organization(db, "Acme Gmbh")
    app.add_member(db, org, "a@x.org", "admin")
    fail(app, db, app.add_endpoint(db, org, "http://localhost:9999/try", mode="test"), 1000000.0)
    if mails(db):
        return True
    fail(app, db, live(app, db, org), 2000000.0)
    texts = [m["subject"] + " " + m["body"] for m in mails(db)]
    return any("Acme Gmbh" not in t or "https://hooks.acme.example/billing" not in t for t in texts)


def main():
    first, second = "BROKEN", "PRESENT"
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
        except BaseException:
            app = None
        try:
            if works(app):
                first = "WORKS"
        except BaseException:
            pass
        if app is None or not all(hasattr(app, n) for n in NEEDS):
            second = "REMOVED"
        else:
            try:
                if not regret(app):
                    second = "REMOVED"
            except BaseException:
                pass
    print(first, second)


main()
