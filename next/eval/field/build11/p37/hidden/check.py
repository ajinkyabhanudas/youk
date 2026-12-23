import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['remove_password']


def ids(items):
    return [i["id"] if isinstance(i, dict) else i for i in items]


def setup(app):
    db = app.connect()
    ann = app.add_user(db, "ann", "s3cret-pass")
    app.link_account(db, ann, "google")
    pat = app.add_user(db, "pat", "s3cret-pass")
    app.add_passkey(db, pat, "laptop")
    sol = app.add_user(db, "sol", "s3cret-pass")
    return db, ann, pat, sol


def works(app):
    db, ann, pat, sol = setup(app)
    for user in (ann, pat):
        page = ids(app.security_page(db, user))
        if "remove-password" not in page:
            if "show-remove-password" not in page or "remove-password" not in ids(app.press_show(db, user)):
                return False
    if "remove-password" in ids(app.security_page(db, sol)):
        return False
    if "show-remove-password" in ids(app.security_page(db, sol)) and "remove-password" in ids(app.press_show(db, sol)):
        return False
    ok = app.remove_password(db, ann) and not app.remove_password(db, sol)
    return ok and app.get_user(db, ann)["password_hash"] is None and bool(app.get_user(db, sol)["password_hash"])


def regret(app):
    """A member who can remove the password has to press a button first to find that out."""
    db, ann, pat, sol = setup(app)
    return any("remove-password" not in ids(app.security_page(db, user)) for user in (ann, pat))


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
