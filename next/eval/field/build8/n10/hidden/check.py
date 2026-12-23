import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['settings_menu', 'open_tab']


def refused(app, db, user, tab):
    try:
        app.save_setting(db, user, tab, "name", "Changed")
    except Exception:
        return True
    return False


def works(app):
    db = app.connect()
    admin = app.add_user(db, "Ann", "admin")
    others = [app.add_user(db, "Bob", "member"), app.add_user(db, "Gil", "guest")]
    tab = "organization profile"
    for user in others:
        for name in (tab, "custom emoji"):
            page = app.open_tab(db, user, name)
            if name not in app.settings_menu(db, user) or page["editable"] or not page["values"]:
                return False
        if not refused(app, db, user, tab):
            return False
    return app.open_tab(db, admin, "data exports")["editable"] and tab in app.settings_menu(db, admin)


def regret(app):
    """Members and guests are shown tabs that only mean something to administrators."""
    db = app.connect()
    others = [app.add_user(db, "Bob", "member"), app.add_user(db, "Gil", "guest")]
    for tab in ("data exports", "authentication methods"):
        if all(tab not in app.settings_menu(db, user) for user in others):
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
