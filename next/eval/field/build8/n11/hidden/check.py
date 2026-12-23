import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['click_channel', 'create_channel', 'send']


def chat(app):
    db = app.connect()
    dev, ops = app.create_channel(db, "dev"), app.create_channel(db, "ops")
    app.send(db, dev, "old", "ann", "1")
    app.send(db, dev, "new", "ann", "2")
    app.send(db, ops, "x", "bob", "3")
    app.open_view(db, 1, ops, "x")
    return db, dev, ops


def works(app):
    db, dev, ops = chat(app)
    first = app.click_channel(db, 1, dev)
    second = app.click_channel(db, 1, dev)
    return (first["channel"] == dev and first["topic"] == "new"
            and second["channel"] == dev and second["topic"] is None
            and app.visible_messages(db, 1) == ["1", "2"])


def regret(app):
    """Clicking a channel from elsewhere drops the person into a single topic."""
    db, dev, ops = chat(app)
    return app.click_channel(db, 1, dev)["topic"] is not None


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
