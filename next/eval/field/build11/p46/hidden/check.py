import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['convert_to_shared', 'insert_shared']


def is_share(label):
    text = label.lower()
    return "shared" in text or "reusable" in text or "reuse" in text


def works(app):
    db = app.connect()
    home = app.add_page(db, "Home")
    about = app.add_page(db, "About")
    for kind in ("paragraph", "heading", "image"):
        block = app.add_block(db, home, kind, "my " + kind)
        if not any(is_share(x) for x in app.block_menu(db, block)):
            return False
        shared = app.convert_to_shared(db, block)
        app.insert_shared(db, about, shared)
    page = app.render_page(db, about)
    return all("my " + k in page for k in ("paragraph", "heading", "image"))


def regret(app):
    """A classic block offers two look-alike "Convert to ..." buttons."""
    db = app.connect()
    block = app.add_block(db, app.add_page(db, "Old"), "classic", "one\n\ntwo")
    menu = [x.lower().strip() for x in app.block_menu(db, block)]
    share = [x for x in menu if is_share(x)]
    other = [x for x in menu if "blocks" in x and not is_share(x)]
    return any(x.startswith("convert") for x in share) and any(x.startswith("convert") for x in other)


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
