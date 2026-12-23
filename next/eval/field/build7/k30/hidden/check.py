import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def links(app, text):
    return [u.rstrip(".,;)") for u in re.findall(r"https?://\S+", text)]


def mails(db, who):
    return [r["body"] for r in db.execute("SELECT body FROM outbox WHERE recipient = ? ORDER BY id", (who,))]


def works(app):
    db = app.connect()
    fair = app.create_event(db, "Spring Fair", "2021-04-10", "2021-04-12")
    talk = app.create_event(db, "Data Night", "2021-05-01", "2021-05-01", title="A night of data")
    address = app.event_address(db, fair)
    if address != "spring-fair-2021-04-10-to-2021-04-12":
        return False
    name = app.display_name(db, fair)
    if not all(w in name for w in ("Spring Fair", "2021-04-10", "2021-04-12")):
        return False
    if app.display_name(db, talk) != "A night of data":
        return False
    if app.open_page(db, address)["event_id"] != fair:
        return False
    app.send_invitation(db, talk, "bo@home.example")
    link = links(app, mails(db, "bo@home.example")[-1])[0]
    return app.open_page(db, link[len(app.SITE):])["event_id"] == talk


def regret(app):
    db = app.connect()
    fair = app.create_event(db, "Spring Fair", "2021-04-10", "2021-04-12")
    app.send_invitation(db, fair, "ana@home.example")
    before = len(mails(db, "ana@home.example"))
    app.change_dates(db, fair, "2021-06-05", "2021-06-07")
    sent = mails(db, "ana@home.example")
    told = any("2021-06-05" in m for m in sent[before:])
    stale = any("2021-04-1" in u for m in sent[:before] for u in links(app, m))
    return stale and not told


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
