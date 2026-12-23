import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))


def attempt(fn, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()
    except (Exception, SystemExit):
        return on_error


def load():
    global app
    import app
    return True


def works():
    db = app.connect()
    app.install(db, "hr")
    if "chat_bot" not in app.installed(db):
        app.install(db, "chat_bot")
    if not {"hr", "chat_bot", "chat", "contacts"} <= set(app.installed(db)):
        return False
    ann = app.add_user(db, "Ann", "ann@x.test")
    form = app.employee_user_form(db, app.add_employee(db, ann, "Cook"))
    wanted = {"name": "Ann", "email": "ann@x.test", "job": "Cook", "notifications": "email", "bot_state": "greeted"}
    return all(form[key] == value for key, value in wanted.items())


def regret():
    db = app.connect()
    app.install(db, "hr")
    if "chat_bot" in app.installed(db):
        app.uninstall(db, "chat_bot")
    if "chat_bot" in app.installed(db) or "hr" not in app.installed(db):
        return True
    ann = app.add_user(db, "Ann", "ann@x.test")
    return app.employee_user_form(db, app.add_employee(db, ann, "Cook"))["name"] != "Ann"


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
