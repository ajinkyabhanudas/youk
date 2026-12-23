import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['editor_styles']


def styles(app, types, rules=()):
    db = app.connect()
    post = app.add_post(db, "p")
    for r in rules:
        app.add_theme_rule(db, *r)
    ids = [app.add_block(db, post, t) for t in types]
    out = app.editor_styles(db, post)
    assert [o["block_id"] for o in out] == ids
    return [o["style"] for o in out]


def works(app):
    out = styles(app, ["paragraph", "list", "paragraph"], [("list", "color", "red")])
    return (all(s["margin-top"] == "14px" and s["margin-bottom"] == "14px" for s in out)
            and out[1]["color"] == "red")


def regret(app):
    """Blocks that need no margin of their own get the built-in one anyway."""
    out = styles(app, ["spacer", "group", "columns", "cover"])
    return any(s.get(k) == "14px" for s in out for k in ("margin-top", "margin-bottom", "margin"))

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
