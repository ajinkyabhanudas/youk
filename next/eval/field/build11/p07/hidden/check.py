import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

NEEDS = ['reset_transfer_form']

def setup(app):
    db = app.connect()
    transfer = app.create_transfer(db, app.add_location(db, "North"), app.add_location(db, "South"))
    mug = app.add_variant(db, "MUG-1", "Mug")
    app.open_form(db, 1, transfer)
    app.click_dropdown(db, 1)
    app.search_variants(db, 1, "mu")
    app.choose_variant(db, 1, mug, 3)
    app.add_item(db, 1)
    return db, transfer


def works(app):
    db, transfer = setup(app)
    app.reset_transfer_form(db, 1)
    form = app.get_form(db, 1)
    return (not form["variant_id"] and not form["query"] and form["transfer_id"] == transfer
            and app.items(db, transfer) == [("MUG-1", 3)])


def regret(app):
    """The dropdown opens by itself."""
    db, _ = setup(app)
    if hasattr(app, "reset_transfer_form"):
        app.reset_transfer_form(db, 1)
    return bool(app.get_form(db, 1)["dropdown_open"])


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
