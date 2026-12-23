import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['play_effects']


def room(app, reduced=False):
    db = app.connect()
    ann, bob, cat = (app.add_user(db, n) for n in ("Ann", "Bob", "Cat"))
    here = app.create_room(db, "Launch", [ann, bob, cat])
    other = app.create_room(db, "Other", [cat])
    viewer = app.connect_client(db, bob, reduced_motion=reduced)
    app.view_room(db, viewer, here)
    away = app.connect_client(db, cat)
    app.view_room(db, away, other)
    return db, ann, here, viewer, away


def played(app, db, sender, here, body):
    message = app.send_message(db, here, sender, body)
    return {(p["client_id"], p["effect"]) for p in app.play_effects(db, message) or []}


def works(app):
    db, ann, here, viewer, away = room(app)
    return (played(app, db, ann, here, "We shipped \U0001F389") == {(viewer, "confetti")}
            and played(app, db, ann, here, "\U0001F386 wow") == {(viewer, "fireworks")}
            and played(app, db, ann, here, "\u2744\ufe0f") == {(viewer, "snowfall")}
            and played(app, db, ann, here, "Plain text") == set())


def regret(app):
    """The viewer's system asks for reduced motion and the animation plays anyway."""
    db, ann, here, viewer, away = room(app, reduced=True)
    return viewer in {c for c, _ in played(app, db, ann, here, "We shipped \U0001F389")}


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
