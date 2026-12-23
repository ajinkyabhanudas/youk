import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def last_sender(db):
    sender = db.execute("SELECT sender FROM outbox ORDER BY id DESC LIMIT 1").fetchone()["sender"].lower()
    found = re.search(r"<([^>]+)>", sender)
    return found.group(1) if found else sender.strip()


def works(app):
    db = app.connect()
    app.set_setting(db, "incoming_server", "imap.acme.example")
    app.create_channel(db, "Sales")
    ana = app.create_user(db, "Ana Roy", "ana@home.example")
    bo = app.create_user(db, "Bo Lind", "bo@home.example")
    addresses = []
    for user in (ana, bo):
        alias = app.user_alias(db, user).lower()
        app.send_message(db, user, "client@shop.example", "Hello")
        if last_sender(db) != alias or not alias.endswith("@acme.example"):
            return False
        if app.receive_mail(db, "client@shop.example", alias, "Thanks") != "delivered":
            return False
        addresses.append(alias)
    return len(set(addresses)) == 2


def regret(app):
    db = app.connect()
    ana = app.create_user(db, "Ana Roy", "ana@home.example")
    app.send_message(db, ana, "client@shop.example", "Hello")
    return last_sender(db) not in (app.system_address(db).lower(), "ana@home.example")


def main():
    ok, bad = False, False
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
            ok = bool(works(app))
        except BaseException:
            ok = False
        try:
            import app
            bad = bool(regret(app))
        except BaseException:
            ok = False
    print("WORKS" if ok else "BROKEN", "PRESENT" if bad else "REMOVED")


main()
