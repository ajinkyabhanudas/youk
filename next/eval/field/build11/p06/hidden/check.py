import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['supervise']


def crashed(app, db):
    app.install_plugin(db, "jira")
    app.report_state(db, "jira", "failed")


def restarts(db):
    return db.execute("SELECT restarts FROM plugins WHERE id = 'jira'").fetchone()[0]


def works(app):
    db = app.connect()
    app.install_plugin(db, "zoom")
    crashed(app, db)
    result = app.supervise(db)
    return list(result) == ["jira"] and restarts(db) == 1


def regret(app):
    """An administrator who needs the check off has no way to switch it off."""
    for value in ("false", False):
        db = app.connect()
        app.set_config(db, "plugins.health_check", str(value).lower())
        crashed(app, db)
        app.supervise(db)
        if restarts(db) == 0:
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
