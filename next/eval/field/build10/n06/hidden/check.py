import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['suggest_mentions']


def company(app):
    db = app.connect()
    ann = app.add_user(db, "Ann")
    app.add_channel(db, "design", "Mockups and reviews")
    app.add_channel(db, "marketing", "Campaigns. For design questions use the other place")
    app.add_channel(db, "finance", "Invoices and budgets")
    app.add_channel(db, "secret", "Invoices under audit", private=True)
    app.add_group(db, "backend", "Owns the servers")
    app.add_group(db, "support", "Answers customers, escalates to backend")
    app.add_group(db, "ops", "Pager rotation")
    return db, ann


def names(app, db, user, typed):
    return [(r["kind"], r["name"]) for r in app.suggest_mentions(db, user, typed)]


def works(app):
    db, ann = company(app)
    return (names(app, db, ann, "fin")[:1] == [("channel", "finance")]
            and names(app, db, ann, "back")[:1] == [("group", "backend")]
            and names(app, db, ann, "invoic") == [("channel", "finance")]
            and names(app, db, ann, "pager") == [("group", "ops")])


def regret(app):
    """Typing one name in full offers another that only mentions it in its description."""
    db, ann = company(app)
    return (("channel", "marketing") in names(app, db, ann, "design")
            or ("group", "support") in names(app, db, ann, "backend"))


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
