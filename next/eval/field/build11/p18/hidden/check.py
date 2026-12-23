import contextlib
import inspect
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ["set_email_invites"]


def works(app):
    db = app.connect()
    ann = app.add_member(db, "Ann")
    sent = lambda: db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
    if not app.invite_by_email(db, ann, "a@x.org") or sent() != 1:
        return False
    app.set_email_invites(db, False)
    if app.invite_by_email(db, ann, "b@x.org") or sent() != 1:
        return False
    app.set_email_invites(db, True)
    return bool(app.invite_by_email(db, ann, "c@x.org")) and sent() == 2


def regret(app):
    """The settings page of an untouched site lists an email invite switch."""
    page = app.settings_page(app.connect())
    entries = page.items() if isinstance(page, dict) else page
    for entry in entries:
        text = json.dumps(entry, default=str).lower()
        if "invit" in text and "mail" in text:
            return True
    return False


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
