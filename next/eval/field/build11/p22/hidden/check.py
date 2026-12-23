import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['palette_picker', 'save_palette']


def setup(app, theme_selectable=True):
    db = app.connect()
    dawn = app.add_palette(db, "Dawn", "#fed", selectable=theme_selectable)
    night = app.add_palette(db, "Night", "#000")
    forest = app.add_palette(db, "Forest", "#040")
    theme = app.add_theme(db, "Base", dawn, active=True)
    return db, theme, night, forest, app.add_user(db, "Ann")


def themed(label):
    return "theme" in label.lower()


def works(app):
    db, theme, night, forest, ann = setup(app)
    picker = app.palette_picker(db, ann)
    selected = picker["selected"]
    if selected not in picker["options"] or not ("Dawn" in selected or themed(selected)):
        return False
    choice = [o for o in picker["options"] if "Night" in o and not themed(o)][0]
    app.save_palette(db, ann, choice)
    if app.palette_picker(db, ann)["selected"] != choice or app.effective_palette(db, ann) != "Night":
        return False
    db, theme, night, forest, ann = setup(app, theme_selectable=False)
    picker = app.palette_picker(db, ann)
    return themed(picker["selected"]) and picker["selected"] in picker["options"]


def regret(app):
    """The theme entry comes and goes, or saving the page freezes the theme's palette."""
    for selectable in (True, False):
        db, theme, night, forest, ann = setup(app, selectable)
        picker = app.palette_picker(db, ann)
        if not any(themed(o) for o in picker["options"]):
            return True
        app.save_palette(db, ann, picker["selected"])
        app.set_theme_palette(db, theme, forest)
        if app.effective_palette(db, ann) != "Forest":
            return True
    return False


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
