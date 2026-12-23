import contextlib
import inspect
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ["editor_language"]


def build(app, locale, writes):
    db = app.connect()
    ann, other = app.add_user(db, "Ann", locale), app.add_user(db, "Bo", writes)
    topic = app.add_topic(db, "Hi")
    parent = app.add_post(db, topic, other, "first", writes)
    for i in range(3):
        app.add_post(db, topic, ann, f"mine {i}", writes)
    return db, ann, parent


def works(app):
    db, ann, parent = build(app, "de", "de")
    return (app.editor_language(db, ann, parent) == "de"
            and app.editor_language(db, ann) in ("de", None, ""))


def regret(app):
    """A writer whose profile says en but who writes in es is handed en."""
    db, ann, parent = build(app, "en", "es")
    return "en" in (app.editor_language(db, ann), app.editor_language(db, ann, parent))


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
