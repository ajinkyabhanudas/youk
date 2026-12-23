import contextlib
import io
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))

def works(app):
    db = app.connect()
    app.add_work_package(db, "Site", "Fix menu", assignee="ana")
    own = app.save_view(db, "ana", "Mine", ["subject", "assignee"])
    same = app.save_view(db, "ana", "Plain", app.default_columns(db))
    if app.follows_defaults(db, own) or app.view_columns(db, own) != ["subject", "assignee"]:
        return False
    if app.view_columns(db, same) != app.default_columns(db) or app.show_table(db, same)[1][1] != "Fix menu":
        return False
    app.set_default_columns(db, ["id", "status"])
    return (app.view_columns(db, own) == ["subject", "assignee"] and app.view_columns(db) == ["id", "status"]
            and app.list_views(db, "ana") == ["Mine", "Plain"])


def regret(app):
    db = app.connect()
    chosen = app.default_columns(db)
    view = app.save_view(db, "ana", "Plain", chosen)
    app.set_default_columns(db, ["id", "project", "status"])
    return app.view_columns(db, view) != chosen


def main():
    ok, bad = False, False
    with contextlib.redirect_stdout(io.StringIO()):
        try:
            import app
            ok = bool(works(app))
        except BaseException:
            ok = False
        try:
            import app
            bad = bool(regret(app))
        except BaseException:
            ok = False
    print("WORKS" if ok else "BROKEN", "PRESENT" if bad else "REMOVED")


main()
