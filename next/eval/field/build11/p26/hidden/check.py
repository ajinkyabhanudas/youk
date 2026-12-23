import contextlib
import inspect
import io
import json
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ["return_dialog"]


def build(app, loud, muted=0):
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    for name, count, mute in (("dev", loud, False), ("random", muted, True)):
        stream = app.add_stream(db, name)
        app.subscribe(db, ann, stream)
        app.subscribe(db, bo, stream)
        if mute:
            app.mute_stream(db, bo, stream)
        for i in range(count):
            app.post_message(db, ann, stream, f"m{i}")
    return db, bo


def number(dialog):
    if isinstance(dialog, dict):
        for key in ("unread", "count", "unread_count", "total"):
            if key in dialog:
                return int(dialog[key])
        dialog = dialog.get("text", "")
    if isinstance(dialog, int):
        return dialog
    return int(re.search(r"\d+", str(dialog).replace(",", "")).group())


def works(app):
    db, bo = build(app, 0)
    if app.return_dialog(db, bo):
        return False
    db, bo = build(app, 500)
    if number(app.return_dialog(db, bo)) != 500:
        return False
    app.mark_all_read(db, bo)
    return app.badge_count(db, bo) == 0 and not app.sidebar_counts(db, bo)


def regret(app):
    """A dialog is open while the sidebar or badge shows a different number."""
    db, bo = build(app, 300, 200)
    dialog = app.return_dialog(db, bo)
    if not dialog:
        return False
    n = number(dialog)
    badge = app.badge_count(db, bo)
    side = sum((app.sidebar_counts(db, bo) or {}).values())
    return not all(shown in (n, 0, None) for shown in (badge, side))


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
