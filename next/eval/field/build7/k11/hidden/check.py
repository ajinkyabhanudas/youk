import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))


def attempt(fn, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()
    except (Exception, SystemExit):
        return on_error


def load():
    global app
    import app
    return True


FRAME = ["abc", "def"]
FLIPPED = ["cba", "fed"]


def works():
    db = app.connect()
    ann, bob = app.create_account(db, "Ann"), app.create_account(db, "Bob")
    call = app.start_call(db, "Design", ann)
    app.join_call(db, call, bob)
    app.set_mirror_camera(db, ann, True)
    if list(app.local_preview(db, ann, FRAME)) != FLIPPED:
        return False
    if list(app.outgoing_video(db, call, ann, FRAME)[bob]) != FRAME:
        return False
    app.set_mirror_camera(db, ann, False)
    return list(app.local_preview(db, ann, FRAME)) == FRAME


def regret():
    db = app.connect()
    ann = app.create_account(db, "Ann")
    return list(app.local_preview(db, ann, FRAME)) != FLIPPED


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
