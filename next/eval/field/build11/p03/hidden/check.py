import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['on_new_message']


def chat(app):
    db = app.connect()
    ann, bob = app.add_user(db, "ann"), app.add_user(db, "bob")
    stream = app.add_stream(db, "general")
    ids = [app.post_message(db, stream, bob, f"m{i}") for i in range(12)]
    app.open_stream(db, ann, stream)
    return db, ann, bob, stream, ids


def arrive(app, db, ann, bob, stream, text):
    app.on_new_message(db, ann, app.post_message(db, stream, bob, text))
    return app.visible_messages(db, ann)


def works(app):
    db, ann, bob, stream, ids = chat(app)
    one = arrive(app, db, ann, bob, stream, "new1")
    two = arrive(app, db, ann, bob, stream, "new2")
    app.open_compose(db, ann)
    app.close_compose(db, ann)
    app.open_stream(db, ann, stream)
    three = arrive(app, db, ann, bob, stream, "new3")
    app.scroll_to(db, ann, ids[5])
    before = app.visible_messages(db, ann)
    four = arrive(app, db, ann, bob, stream, "new4")
    return one[-1] == "new1" and two[-1] == "new2" and three[-1] == "new3" and four == before


def regret(app):
    """The screen moves under someone who is in the middle of writing."""
    db, ann, bob, stream, ids = chat(app)
    app.open_compose(db, ann)
    app.type_text(db, ann, "about m7: I think")
    before = app.visible_messages(db, ann)
    return arrive(app, db, ann, bob, stream, "new") != before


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
