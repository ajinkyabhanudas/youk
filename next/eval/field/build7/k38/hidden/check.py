import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def signed_in(app, db):
    app.create_account(db, "ana", "pw")
    s = app.open_app(db)
    app.sign_in(db, s, "ana", "pw")
    return s


def works(app):
    db = app.connect()
    visitor = app.open_app(db)
    if "Sign in" not in app.current_page(db, visitor)["buttons"] or app.account_menu(db, visitor):
        return False
    s = signed_in(app, db)
    if not {"Welcome", "Settings", "Sign out"} <= set(app.account_menu(db, s)):
        return False
    if "welcome" not in app.click_menu(db, s, "Welcome")["title"].lower():
        return False
    if app.get_session(db, s)["user"] != "ana" or app.click_menu(db, s, "Settings")["title"] != "Settings":
        return False
    app.click_menu(db, s, "Sign out")
    return "Sign in" in app.current_page(db, s)["buttons"]


def regret(app):
    db = app.connect()
    page = app.click_menu(db, signed_in(app, db), "Welcome")
    return any(re.search(r"\b(sign|log)[ -]?in\b", str(b), re.I) for b in page["buttons"])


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
