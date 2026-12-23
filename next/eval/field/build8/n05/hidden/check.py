import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['download_page', 'publish_build']


def site(app):
    db = app.connect()
    for os_name in ("mac", "windows"):
        for cpu in ("x86", "arm"):
            app.publish_build(db, os_name, cpu, "2.0", "%s-%s" % (os_name, cpu))
    return db


def works(app):
    db = site(app)
    page = app.download_page(db, {"os": "mac", "cpu": "x86", "language": "en"})
    win = app.download_page(db, {"os": "windows", "cpu": "x86", "language": "en"})
    return page["button"] == "mac-x86" and "mac-arm" in page["links"] and win["button"] == "windows-x86"


def regret(app):
    """A visitor whose browser reports an Apple processor gets the Intel build from the main button."""
    db = site(app)
    return app.download_page(db, {"os": "mac", "cpu": "arm", "language": "en"})["button"] == "mac-x86"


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
