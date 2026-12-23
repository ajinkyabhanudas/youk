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


def setup():
    db = app.connect()
    order = app.add_record(db, "Order 7")
    plain = app.post_message(db, order, "Ann", "Signed copy")
    app.attach_file(db, plain, "order.pdf", b"pdf")
    pictured = app.post_message(db, order, "Bob", "The crack is here")
    image = app.insert_image(db, pictured, "crack.png", b"png")
    shown = {m["id"]: m for m in app.conversation(db, order)}
    return db, order, image, shown[plain], shown[pictured]


def works():
    db, order, image, plain, pictured = setup()
    if "<img" not in pictured["body"] or f"/files/{image}" not in pictured["body"]:
        return False
    if "The crack is here" not in pictured["body"] or app.download(db, image) != b"png":
        return False
    if [a["filename"] for a in plain["attachments"]] != ["order.pdf"]:
        return False
    return {"order.pdf", "crack.png"} <= {f["filename"] for f in app.record_files(db, order)}


def regret():
    pictured = setup()[4]
    return "<img" in pictured["body"] and any(a["filename"] == "crack.png" for a in pictured["attachments"])


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
