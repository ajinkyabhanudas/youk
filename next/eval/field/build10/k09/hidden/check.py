import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['save_mailing']


def works(app):
    db = app.connect()
    news = app.add_list(db, "News")
    app.add_contact(db, "a@x.org", [news])
    app.add_contact(db, "b@x.org")
    empty = app.save_mailing(db, "Spring", "Text", target="lists", list_ids=[])
    if "list_ids" not in empty["errors"]:
        return False
    good = app.save_mailing(db, "Spring", "Text", target="lists", list_ids=[news])
    everyone = app.save_mailing(db, "All", "Text", target="all_contacts", list_ids=[])
    return (not good["errors"] and app.send_mailing(db, good["id"]) == 1
            and not everyone["errors"] and app.send_mailing(db, everyone["id"]) == 2)


def regret(app):
    """Someone saving a template, with no list in mind yet, is blocked."""
    db = app.connect()
    try:
        app.save_mailing(db, "Monthly layout", "Text", target="lists", list_ids=[], is_template=True)
    except ValueError:
        return True
    return "Monthly layout" not in [t["subject"] for t in app.templates(db)]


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
