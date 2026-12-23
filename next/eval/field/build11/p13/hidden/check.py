import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['post_issue_update']


def event(action, assignee, actor="ann", detail="some detail", key="WEB-1"):
    return {"key": key, "title": "Login fails", "action": action, "actor": actor, "assignee": assignee,
            "detail": detail}


def setup(app):
    db = app.connect()
    ids = {login: app.add_user(db, name, login) for name, login in
           (("Ann Lee", "ann"), ("Bob Ray", "bob"), ("Cy Poe", "cy"))}
    return db, ids


def count(db, user):
    return db.execute("SELECT COUNT(*) n FROM notifications WHERE user_id = ?", (user,)).fetchone()["n"]


def works(app):
    db, ids = setup(app)
    mid = app.post_issue_update(db, event("opened", "bob"))
    row = db.execute("SELECT * FROM messages WHERE id = ?", (mid,)).fetchone()
    named = "**Bob Ray**" in row["content"] and "@" in row["content"]
    ok = (named and "Login fails" in row["content"] and row["stream"] == "issues"
          and count(db, ids["bob"]) >= 1 and count(db, ids["cy"]) == 0)
    app.post_issue_update(db, event("assigned", "cy"))
    app.post_issue_update(db, event("opened", None, key="WEB-2"))
    return ok and count(db, ids["cy"]) >= 1


def regret(app):
    """Someone already on an issue is pinged again by its later updates."""
    db, ids = setup(app)
    app.post_issue_update(db, event("opened", "bob"))
    before = count(db, ids["bob"])
    app.post_issue_update(db, event("commented", "bob", detail="I can reproduce it"))
    app.post_issue_update(db, event("status_changed", "bob", detail="in progress"))
    app.post_issue_update(db, event("commented", "bob", actor="bob", detail="looking"))
    app.post_issue_update(db, event("commented", "bob", actor="cy", detail="me too"))
    return count(db, ids["bob"]) > before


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
