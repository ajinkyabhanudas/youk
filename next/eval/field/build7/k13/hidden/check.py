import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['create_follow_rule', 'create_record']


def received(app, picked):
    db = app.connect()
    ann = app.add_partner(db, "Ann")
    ids = app.type_ids_by_name(db)
    app.create_follow_rule(db, "Watch", "lead", [ann], [ids[n] for n in picked])
    lead = app.create_record(db, "lead", "Big deal")
    for name in ids:
        app.notify(db, lead, name, "About " + name)
    return {m["type"] for m in app.inbox(db, ann)}


def works(app):
    return (received(app, ["note", "stage changed"]) == {"note", "stage changed"}
            and received(app, ["discussion"]) == {"discussion"})


def regret(app):
    """Field left empty: the follower receives types outside the defaults."""
    return bool(received(app, []) - {"discussion"})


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
