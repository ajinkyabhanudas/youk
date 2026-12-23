import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['handle_push']


def push(branch):
    return {"repo": "web", "ref": "refs/heads/" + branch, "pusher": "dana",
            "commits": [{"id": "a1b2c3d4e5f6", "message": "Fix login form"},
                        {"id": "0f9e8d7c6b5a", "message": "Update footer"}]}


def company(app):
    db = app.connect()
    app.add_repository(db, "web")
    return db


def works(app):
    db = company(app)
    app.handle_push(db, push("main"))
    rows = app.messages(db)
    if len(rows) != 1:
        return False
    text = rows[0]["topic"] + " " + rows[0]["body"]
    return all(part in text for part in ("main", "dana", "Fix login form", "Update footer"))


def regret(app):
    """Short-lived branches fill the channel."""
    db = company(app)
    for branch in ("tmp-try-1", "dana/experiment"):
        app.handle_push(db, push(branch))
    return len(app.messages(db)) > 0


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
