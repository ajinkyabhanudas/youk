import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['admin_plugins']


def setup(app):
    db = app.connect()
    app.install_plugin(db, "chat", "3.1", bundled=True, settings={"chat_on": "true"})
    app.install_plugin(db, "checklists", "1.2", bundled=True)
    app.install_plugin(db, "calendar", "0.3", settings={"week_start": "mon"})
    app.install_plugin(db, "akismet", "2.0")
    app.set_enabled(db, "akismet", False)
    return db


def works(app):
    rows = {r["name"]: r for r in app.admin_plugins(setup(app))}
    cal, spam = rows["calendar"], rows["akismet"]
    return (cal["version"] == "0.3" and cal["settings"]["week_start"] == "mon" and bool(cal["enabled"])
            and spam["version"] == "2.0" and not spam["enabled"] and "title" not in cal["settings"])


def regret(app):
    """The list shows plugins that are part of the product."""
    result = app.admin_plugins(setup(app))
    return any(r["name"] in ("chat", "checklists") for r in result)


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
