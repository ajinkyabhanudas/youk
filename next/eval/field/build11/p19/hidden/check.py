import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['subject_suggestions']


def chat(app):
    db = app.connect()
    dev, fun = app.add_stream(db, "dev"), app.add_stream(db, "fun")
    for subject in ("release plan", "release notes", "lunch"):
        app.post_message(db, dev, "ann", subject, "x")
    app.post_message(db, fun, "ann", "relay race", "x")
    return db, dev


def works(app):
    db, dev = chat(app)
    found = app.subject_suggestions(db, dev, "rel")
    return (all(s in found for s in ("release plan", "release notes", "rel"))
            and "lunch" not in found and "relay race" not in found)


def regret(app):
    """A dropdown that offers only what was just typed."""
    db, dev = chat(app)
    return any(app.subject_suggestions(db, dev, typed) for typed in ("budget", "offsite ideas"))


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
