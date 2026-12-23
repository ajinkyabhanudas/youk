import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

NEEDS = ['ring_mobile']

def setup(app, switch):
    db = app.connect()
    acme, other = app.add_account(db, "Acme"), app.add_account(db, "Other")
    a = app.add_agent(db, acme, "ann", "tok-a")
    b = app.add_agent(db, acme, "bob", "tok-b")
    app.add_agent(db, acme, "cat")
    app.add_agent(db, other, "dan", "tok-d")
    app.set_feature(db, acme, "voice", True)
    if switch:
        app.set_feature(db, acme, "mobile_ringing", True)
    return db, acme, other, {a, b}


def rung(db):
    return {r[0] for r in db.execute("SELECT agent_id FROM push_messages")}


def call(app, db, account):
    call_id = app.incoming_call(db, account, "+100")
    if not rung(db) and hasattr(app, "ring_mobile"):
        app.ring_mobile(db, account, call_id)
    return call_id


def works(app):
    db, acme, other, phones = setup(app, True)
    if not any(s["name"] == "mobile_ringing" for s in app.admin_console(db, acme)):
        return False
    if app.incoming_call(db, other, "+100") is not None or rung(db):
        return False
    return call(app, db, acme) is not None and rung(db) == phones


def regret(app):
    """Turning on voice alone leaves the phones silent."""
    db, acme, _, _ = setup(app, False)
    call(app, db, acme)
    return not rung(db)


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
