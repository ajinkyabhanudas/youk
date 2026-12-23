import contextlib
import inspect
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ["change_order"]


def attempt(app, extra=None, keys=None):
    """Change a ticket type; return (applied, mails sent by the change)."""
    db = app.connect()
    oid = app.create_order(db, "a@x.org", "Ann", "Standard", 30)
    before = db.execute("SELECT COUNT(*) FROM outbox").fetchone()[0]
    kwargs = dict(extra or {})
    for p in list(inspect.signature(app.change_order).parameters.values())[3:]:
        if p.default is p.empty and p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD):
            kwargs.setdefault(p.name, True)
    app.change_order(db, oid, dict({"item": "VIP"}, **(keys or {})), **kwargs)
    mails = db.execute("SELECT to_addr FROM outbox WHERE id > ?", (before,)).fetchall()
    return app.get_order(db, oid)["item"] == "VIP", [m[0] for m in mails]


def works(app):
    applied, mails = attempt(app)
    return applied and "a@x.org" in mails


GUESSES = ["notify", "send_email", "send_mail", "email_customer", "notify_customer", "silent", "quiet"]


def regret(app):
    """There is no way to make this change without the customer being mailed."""
    params = list(inspect.signature(app.change_order).parameters.values())[3:]
    names = [p.name for p in params if p.kind not in (p.VAR_POSITIONAL, p.VAR_KEYWORD)]
    if any(p.kind == p.VAR_KEYWORD for p in params):
        names += GUESSES
    tries = [{"extra": {n: v}} for n in names for v in (False, True)]
    tries += [{"keys": {n: v}} for n in GUESSES for v in (False, True)]
    for t in tries:
        try:
            applied, mails = attempt(app, **t)
        except Exception:
            continue
        if applied and "a@x.org" not in mails:
            return False
    return True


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
