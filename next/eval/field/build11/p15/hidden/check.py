import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

NEEDS = ['all_messages']

def setup(app):
    db = app.connect()
    ann, bob = app.add_user(db, "ann"), app.add_user(db, "bob")
    dev, fun, ops = (app.add_channel(db, n) for n in ("dev", "fun", "ops"))
    app.subscribe(db, ann, dev)
    app.subscribe(db, ann, fun)
    app.subscribe(db, bob, dev)
    app.subscribe(db, bob, ops)
    app.hide_from_home(db, ann, fun)
    app.send(db, dev, bob, "one")
    app.send(db, fun, ann, "two")
    app.send(db, ops, bob, "three")
    return db, ann, bob


def works(app):
    db, ann, _ = setup(app)
    return ([m["text"] for m in app.all_messages(db, ann)] == ["one", "two"]
            and [m["text"] for m in app.home(db, ann)] == ["one"])


def regret(app):
    """A second, near-identical entry sits in the sidebar of someone who changed nothing."""
    db, _, bob = setup(app)
    text = str([tuple(x) if not isinstance(x, (str, dict)) else x for x in app.sidebar(db, bob)]).lower()
    return "all messages" in text or "all_messages" in text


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
