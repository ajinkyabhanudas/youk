import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def shown(db, user):
    return [((r["title"] or ""), (r["body"] or "")) for r in
            db.execute("SELECT title, body FROM dialogs WHERE user = ? ORDER BY id", (user,))]


def works(app):
    db = app.connect()
    room = app.create_room(db, "Team", ["ana", "bo"], encrypted=True)
    app.add_device(db, "bo", "Pixel")
    tablet = app.add_device(db, "bo", "Tablet")
    app.set_device_state(db, tablet, "blocked")
    app.click_padlock(db, "ana", room)
    dialogs = shown(db, "ana")
    text = " ".join(dialogs[-1]).lower()
    return all(w in text for w in ("pixel", "tablet", "unverified", "blocked"))


def regret(app):
    db = app.connect()
    room = app.create_room(db, "Team", ["ana", "bo"], encrypted=True)
    app.set_device_state(db, app.add_device(db, "bo", "Pixel"), "verified")
    app.mark_devices_seen(db, "ana", room)
    app.click_padlock(db, "ana", room)
    for title, body in shown(db, "ana"):
        body = body.lower().replace("\u2019", "'")
        if "contains devices that you haven't seen before" in body:
            return True
        calm = re.search(r"\b(no|not any|any|all|every|already|none)\b", body)
        if title.strip().lower() == "unknown devices" and not calm:
            return True
    return False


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
