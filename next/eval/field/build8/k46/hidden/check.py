import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def setup(app):
    db = app.connect()
    old = app.add_topic(db, "Old", "support", ["howto"])
    app.add_topic(db, "Mid", "support", ["howto"])
    app.add_topic(db, "Last", "support")
    app.add_topic(db, "Other", "lounge")
    app.like_topic(db, old)
    app.read_topic(db, "ana", old)
    app.add_to_sidebar(db, "ana", "category", "support")
    app.add_to_sidebar(db, "ana", "tag", "howto")
    return db


def opened(app, db, viewing):
    return {k["label"]: app.open_url(db, "ana", k["url"]) for k in app.sidebar_links(db, "ana", viewing)}


def works(app):
    db = setup(app)
    return opened(app, db, "latest") == {"support": ["Last", "Mid", "Old"], "howto": ["Mid", "Old"]}


def regret(app):
    db = setup(app)
    return not opened(app, db, "latest") == opened(app, db, "new") == opened(app, db, "top")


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
