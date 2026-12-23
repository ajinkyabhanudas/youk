import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['press_key', 'search', 'create_topic', 'reply']


def forum(app):
    db = app.connect()
    topic = app.create_topic(db, "Long one")
    ids = [app.reply(db, topic, "ann", "needle" if i == 50 else "post %d" % i) for i in range(60)]
    return db, topic, ids


def works(app):
    db, topic, ids = forum(app)
    got = app.press_key(db, {"name": "topic", "topic_id": topic}, "ctrl+f")
    return (got["action"] == "open_search" and got["topic_id"] == topic
            and app.search(db, "needle", got["topic_id"]) == [ids[50]]
            and app.press_key(db, {"name": "latest"}, "/")["action"] == "open_search")


def regret(app):
    """The browser's own find command is taken over."""
    db, topic, ids = forum(app)
    return app.press_key(db, {"name": "topic", "topic_id": topic}, "ctrl+f")["action"] != "browser"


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
