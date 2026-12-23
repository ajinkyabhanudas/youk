import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['template_rights', 'change_template']


def works(app):
    db = app.connect()
    ann = app.create_user(db, "ann")
    client = app.create_user(db, "client", kind="portal")
    if list(app.template_rights(db)) != ["employee"]:
        return False
    app.create_group(db, "calendar")
    if "calendar" not in app.change_template(db, add=["calendar"]):
        return False
    bob = app.create_user(db, "bob")
    if not all({"employee", "calendar"} <= set(app.rights(db, u)) for u in (ann, bob)):
        return False
    if "calendar" in app.rights(db, client):
        return False
    app.change_template(db, remove=["calendar"])
    return "calendar" not in app.rights(db, app.create_user(db, "cat")) and "calendar" not in app.template_rights(db)


def regret(app):
    """An app is installed and ordinary employees become its managers."""
    db = app.connect()
    admin, ann = app.create_user(db, "admin"), app.create_user(db, "ann")
    app.install_app(db, "sales", admin)
    new = app.create_user(db, "new")
    return any("sales manager" in app.rights(db, u) for u in (ann, new))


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
