import contextlib
import inspect
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ["set_reposts_hidden"]


def build(app):
    db = app.connect()
    me, ann, bo, cy = (app.add_user(db, n) for n in ("Me", "Ann", "Bo", "Cy"))
    app.follow(db, me, ann)
    app.follow(db, me, cy)
    app.set_reposts_hidden(db, me, ann, True)
    return db, me, ann, bo, cy


def works(app):
    db, me, ann, bo, cy = build(app)
    one, two = app.publish(db, bo, "bo one"), app.publish(db, bo, "bo two")
    app.publish(db, ann, "ann own")
    app.repost(db, ann, one)
    app.repost(db, cy, two)
    feed = str(app.home_feed(db, me))
    if "bo one" in feed or "bo two" not in feed or "ann own" not in feed:
        return False
    app.set_reposts_hidden(db, me, ann, False)
    return "bo one" in str(app.home_feed(db, me))


def regret(app):
    """Someone whose reposts I hid reposts my post and I never hear of it."""
    db, me, ann, bo, cy = build(app)
    mine = app.publish(db, me, "mine")
    before = len(app.notifications(db, me))
    app.repost(db, ann, mine)
    return len(app.notifications(db, me)) == before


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
