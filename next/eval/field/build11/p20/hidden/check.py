import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['zoomed_sidebar']


def view(app):
    db = app.connect()
    ann, bob = app.add_user(db, "Ann"), app.add_user(db, "Bob")
    general = app.add_channel(db, "general")
    app.subscribe(db, ann, general)
    for n in range(8):
        app.send(db, general, "t%d" % n, bob, "hi")
    return [str(r["text"] if isinstance(r, dict) else r) for r in app.zoomed_sidebar(db, ann, general)]


def is_topic(text):
    return text in ["t%d" % n for n in range(8)]


def heading(text):
    return text.strip().rstrip(":").upper() == "TOPICS"


def works(app):
    texts = view(app)
    topics = [i for i, t in enumerate(texts) if is_topic(t)]
    heads = [i for i, t in enumerate(texts) if heading(t)]
    return ([texts[i] for i in topics] == ["t%d" % n for n in range(7, -1, -1)]
            and any("general" in t for t in texts) and len(heads) == 1 and heads[0] < topics[0])


def regret(app):
    """The first thing under the heading is something other than a topic."""
    texts = view(app)
    return any(heading(t) and i + 1 < len(texts) and not is_topic(texts[i + 1]) for i, t in enumerate(texts))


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
