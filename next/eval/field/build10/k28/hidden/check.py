import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])


def fresh():
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    return app, db, [app.add_user(db, n) for n in ("ana", "ben", "cleo")]


def answers(app, db, conversation, viewer):
    return sum(m["author"] == app.BOT_NAME and bool(m["body"]) for m in app.read_conversation(db, conversation, viewer))


def works():
    """The first mention in a conversation and in a record's thread is answered for the person who wrote it."""
    app, db, (ana, ben, cleo) = fresh()
    for kind in ("chat", "record"):
        place = app.open_conversation(db, "Place " + kind, [ana, ben], kind=kind)
        app.post_message(db, place, ana, "Good morning @ben")
        if answers(app, db, place, ana):
            return False
        posted = app.post_message(db, place, ana, "Hello @helper")
        if db.execute("SELECT body FROM messages WHERE id = ?", (posted,)).fetchone()[0] != "Hello @helper":
            return False
        if answers(app, db, place, ana) != 1:
            return False
    return True


def present():
    """The thread fills up with bot replies for the others who read it."""
    app, db, (ana, ben, cleo) = fresh()
    for kind in ("chat", "record"):
        place = app.open_conversation(db, "Order 7", [ana, ben, cleo], kind=kind)
        for n in range(5):
            app.post_message(db, place, ana, "@helper status %d" % n)
            app.post_message(db, place, ben, "asked @helper as well %d" % n)
        if answers(app, db, place, cleo) > 2:
            return True
    return False


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
