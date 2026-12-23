import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['list_outline']


def filled(app, db, kind, child, allowed=None):
    block = app.add_block(db, kind, allowed=allowed)
    a = app.add_block(db, child, block, "a")
    b = app.add_block(db, child, block, "b")
    return block, a, b


def works(app):
    db = app.connect()
    group, a, b = filled(app, db, "group", "paragraph")
    app.move_block(db, b, 0)
    outline = app.list_outline(db, group)
    ok = [o["id"] for o in outline] == [b, a] and outline[0]["label"] == "b" and outline[0]["type"] == "paragraph"
    buttons = filled(app, db, "buttons", "button", ["button"])[0]
    empty = app.add_block(db, "group")
    limited = app.add_block(db, "buttons", allowed=["button"])
    ok = ok and all("list" in app.settings_tabs(db, i) for i in (group, buttons, empty, limited))
    others = (app.add_block(db, "paragraph"), app.add_block(db, "columns"))
    return ok and all("list" not in app.settings_tabs(db, i) and "settings" in app.settings_tabs(db, i)
                      for i in others)


def regret(app):
    """An empty block that accepts nothing inside still gets the tab."""
    db = app.connect()
    blocks = [app.add_block(db, kind, allowed=[]) for kind in ("group", "buttons", "social_links")]
    return any("list" in app.settings_tabs(db, i) for i in blocks)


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
