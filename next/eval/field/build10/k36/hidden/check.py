import sqlite3
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])


def edit_with(options):
    """Type and change each option in turn. Returns the number of 'saved' notifications after each."""
    import app
    db = sqlite3.connect(":memory:")
    app.init(db)
    page = app.add_page(db, "Home", "Welcome")
    counts = []
    for n, name in enumerate(options):
        app.edit_content(db, page, 1, "Text %d" % n)
        app.set_option(db, page, 1, name, "v%d" % n)
        if app.OPTIONS[name] and app.page_content(db, page) != "Text %d" % n:
            raise ValueError("content was not saved")
        counts.append(sum("saved" in str(t).lower() for t in app.take_notifications(db, 1)))
    return counts


def works():
    """The first time the page reloads, the editor learns the content was saved."""
    return sum(edit_with(["text_color", "header_layout"])) >= 1


def present():
    """An editor trying out layouts is told the same thing over and over."""
    return sum(edit_with(["header_layout", "header_layout", "footer_layout", "font_family"])) > 1


try:
    w = bool(works())
except Exception:
    w = False
try:
    p = bool(present())
except Exception:
    p = w
print("WORKS" if w else "BROKEN", "PRESENT" if p else "REMOVED")
