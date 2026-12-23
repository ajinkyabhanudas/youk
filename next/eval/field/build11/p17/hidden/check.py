import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['send_from_screen']

def setup(app):
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    app.post_message(db, bo, "general", "lunch", "noon?")
    app.post_message(db, bo, "dev", "build", "it failed")
    app.open_conversation(db, ann, "general", "lunch")
    return db, ann


def works(app):
    db, ann = setup(app)
    app.send_from_screen(db, ann, "general", "lunch", "yes")
    if tuple(app.current_screen(db, ann)) != ("general", "lunch"):
        return False
    app.send_from_screen(db, ann, "dev", "build", "looking")
    return (app.conversation(db, "general", "lunch") == ["noon?", "yes"]
            and app.conversation(db, "dev", "build") == ["it failed", "looking"])


def regret(app):
    """Sending elsewhere moves the sender off what they were reading."""
    db, ann = setup(app)
    result = app.send_from_screen(db, ann, "dev", "build", "looking")
    if isinstance(result, dict):
        result = (result.get("channel"), result.get("topic"))
    moved = isinstance(result, (tuple, list)) and tuple(result) == ("dev", "build")
    return moved or tuple(app.current_screen(db, ann)) != ("general", "lunch")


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
