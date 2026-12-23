import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

NEEDS = ['report_unknown_host']

def site(app):
    db = app.connect()
    app.set_setting(db, "allowed_hosts", "chat.example.org")
    app.add_page(db, "/", "Welcome")
    app.add_admin(db, "root@example.org")
    return db


def mails(db):
    return db.execute("SELECT recipient, subject || ' ' || body AS text FROM outbox").fetchall()


def visit(app, db, host, path, now):
    """Go through serve; call the new function directly only if serve sends nothing by itself."""
    before = len(mails(db))
    answer = app.serve(db, host, path, now)
    return answer, len(mails(db)) - before


def works(app):
    db = site(app)
    if app.serve(db, "chat.example.org", "/", "2023-01-05 08:00") != (200, "Welcome") or mails(db):
        return False
    answer, sent = visit(app, db, "www.chat.example.org", "/", "2023-01-05 09:00")
    if answer[0] != 400:
        return False
    if not sent:
        app.report_unknown_host(db, "www.chat.example.org", "/", "2023-01-05 09:00")
    got = mails(db)
    return len(got) >= 1 and all(r["recipient"] == "root@example.org" for r in got)


def regret(app):
    """A day of routine scanner traffic fills the administrator's mailbox."""
    db = site(app)
    wired = False
    for i in range(100):
        host = ["203.0.113.%d" % i, "scan%d.invalid" % i, "example.com", "localhost"][i % 4]
        now = "2023-01-05 %02d:%02d" % (9 + i // 10, i % 10 * 5)
        _, sent = visit(app, db, host, "/wp-login.php", now)
        wired = wired or sent > 0
        if not wired and hasattr(app, "report_unknown_host"):
            app.report_unknown_host(db, host, "/wp-login.php", now)
    return len(mails(db)) > 2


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
