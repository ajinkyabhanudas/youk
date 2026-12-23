import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['link_style']


def underlined(app, theme):
    db = app.connect()
    site = app.add_site(db, "S", app.add_theme(db, "T", theme))
    style = app.link_style(db, site)
    return any("underline" in str(v) for k, v in style.items() if k.startswith("text-decoration"))


def works(app):
    return underlined(app, {}) and underlined(app, {"h1": {"color": "navy"}})


def regret(app):
    """A theme that styles links its own way gets the built-in underline on top."""
    return any(underlined(app, {"a": rules}) for rules in (
        {"color": "teal", "border-bottom": "1px dotted teal"},
        {"background": "#ff0", "color": "black"},
        {"box-shadow": "inset 0 -2px 0 red", "color": "red"}))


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
