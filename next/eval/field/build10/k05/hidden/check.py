import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['export_site']


import json


def exported(app):
    db = app.connect()
    ann = app.add_user(db, "Ann", "ann@x.org")
    post = app.add_post(db, "Hello", "Hi there", ann, ["news"])
    member = app.add_member(db, "m@x.org", True)
    app.add_label(db, "vip")
    app.record_open(db, member, post)
    app.send_newsletter(db, post)
    data = app.export_site(db)
    return json.loads(data) if isinstance(data, (str, bytes)) else data


def find(data, key):
    if isinstance(data, dict):
        if key in data:
            return data[key]
        data = list(data.values())
    if isinstance(data, list):
        for value in data:
            found = find(value, key)
            if found is not None:
                return found
    return None


def works(app):
    data = exported(app)
    return (find(data, "posts")[0]["title"] == "Hello" and find(data, "posts")[0]["body"] == "Hi there"
            and find(data, "tags")[0]["name"] == "news" and find(data, "users")[0]["email"] == "ann@x.org"
            and find(data, "members")[0]["email"] == "m@x.org")


def regret(app):
    """The file holds tables that import_site never reads."""
    data = exported(app)
    return any(find(data, t) for t in ("migrations", "job_log", "email_opens"))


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
