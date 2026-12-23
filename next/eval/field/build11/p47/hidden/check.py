import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

NEEDS = ['select_in_filtered']

def chat(app):
    db = app.connect()
    ann = app.add_user(db, "ann")
    ids = [app.send(db, c, ann, t) for c, t in
           (("lunch", "a"), ("release", "b"), ("lunch", "c"), ("lunch", "d"))]
    app.select_in_main(db, ann, ids[2])
    app.select_in_filtered(db, ann, ids[3])
    return db, ann, ids


def works(app):
    db, ann, ids = chat(app)
    main = {m["id"]: list(m["markers"]) for m in app.main_list(db, ann)}
    filtered = {m["id"]: list(m["markers"]) for m in app.filtered_list(db, ann, "lunch")}
    return (main[ids[2]] == ["selected"] and not any(v for k, v in main.items() if k != ids[2])
            and sorted(filtered) == [ids[0], ids[2], ids[3]] and bool(filtered[ids[3]])
            and app.selected_in_main(db, ann) == ids[2])


def regret(app):
    """More than one marker shows in the filtered view."""
    db, ann, _ = chat(app)
    return sum(len(m["markers"]) for m in app.filtered_list(db, ann, "lunch")) > 1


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
