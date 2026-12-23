import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['settings_panels', 'deactivated_users']


def org(app):
    db = app.connect()
    boss = app.add_user(db, "Boss", "boss@example.com", "admin")
    ann = app.add_user(db, "Ann", "ann@example.com")
    for name in ("Zed", "Cal"):
        app.deactivate_user(db, app.add_user(db, name, name + "@example.com"))
    return db, boss, ann


def works(app):
    db, boss, ann = org(app)
    for who in (boss, ann):
        panels = app.settings_panels(db, who)
        if "deactivated" not in list(panels["shown"]) + list(panels["more"]):
            return False
        if list(app.deactivated_users(db, who)) != ["Cal", "Zed"]:
            return False
    return "deactivated" in app.settings_panels(db, boss)["shown"]


def regret(app):
    """An ordinary member has the panel in front of them without asking."""
    db, boss, ann = org(app)
    return "deactivated" in app.settings_panels(db, ann)["shown"]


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
