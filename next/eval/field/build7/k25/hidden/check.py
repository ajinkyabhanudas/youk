import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['sso_login']


def signed_in(app, db, *args):
    try:
        token = app.sso_login(db, *args)
    except Exception:
        return None
    return app.current_user(db, token) if token else None


def works(app):
    db = app.connect()
    if signed_in(app, db, "okta", "u-1", "zoe", "Zoe") != "zoe":
        return False
    zoe = app.find_user(db, "zoe")["id"]
    app.add_member(db, app.add_project(db, "Website"), zoe)
    token = app.sso_login(db, "okta", "u-1", "zoe", "Zoe")
    if app.my_projects(db, token) != ["Website"]:
        return False
    if signed_in(app, db, "okta", "u-2", "zoe", "Another Zoe") is not None:
        return False
    return signed_in(app, db, "okta", "u-3", "yan", "Yan") == "yan"


def regret(app):
    """People with a manual or directory account cannot start using single sign-on."""
    db = app.connect()
    app.create_user(db, "maya", "Maya", "s3cret")
    app.import_directory(db, [("omar", "Omar")])
    return (signed_in(app, db, "okta", "u-7", "maya", "Maya") != "maya"
            or signed_in(app, db, "okta", "u-8", "omar", "Omar") != "omar")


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
