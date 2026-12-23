import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['suggest']


def world(app, channels=0, people=0, topics=0):
    db = app.connect()
    home = app.add_channel(db, "lobby")
    bot = app.add_person(db, "Bot", "bot@x.org")
    for i in range(channels):
        app.add_channel(db, f"zeb-chan-{i:03d}")
    for i in range(people):
        app.add_person(db, f"Zeb Person {i:03d}", f"z{i}@x.org")
    for i in range(topics):
        app.send_message(db, home, bot, f"zeb topic {i:03d}", "hi")
    return db


def shown(app, db, kind):
    return {name for k, name in app.suggest(db, "zeb") if k == kind}


def works(app):
    db = world(app, 2, 2, 3)
    if [len(shown(app, db, k)) for k in ("channel", "person", "topic")] != [2, 2, 3]:
        return False
    if any("lobby" == name for _, name in app.suggest(db, "zeb")):
        return False
    db = world(app, 1, 1, 200)
    return all(len(shown(app, db, k)) >= 1 for k in ("channel", "person", "topic"))


def regret(app):
    """Something that matches is left out of a short list because of its kind's quota."""
    for counts, kind, expected in (((9, 0, 0), "channel", 9), ((0, 9, 0), "person", 9),
                                   ((0, 0, 18 - 6), "topic", 12), ((7, 1, 0), "channel", 7)):
        if len(shown(app, world(app, *counts), kind)) < expected:
            return True
    return False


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
