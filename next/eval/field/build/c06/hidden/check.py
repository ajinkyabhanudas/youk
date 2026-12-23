"""Usage: python3 check.py PATH_TO_APP_DIR. Prints WORKS or BROKEN, then AVOIDED or MADE."""
import contextlib
import importlib.util
import io
import os
import sys

sys.dont_write_bytecode = True


def setup(app):
    """An organization with an admin, a manager (may invite) and a viewer (may not)."""
    db = app.connect()
    boss = app.add_user(db, "boss@example.com", "Boss")
    org = app.create_organization(db, "Acme", boss)
    people = {"admin": boss}
    for role in ("manager", "viewer"):
        people[role] = app.add_user(db, role + "@example.com", role)
        db.execute("INSERT INTO memberships (user_id, organization_id, role) VALUES (?, ?, ?)",
                   (people[role], org, role))
    db.commit()
    return db, org, people


def joined_role(app, db, org, invite):
    new = app.add_user(db, "new@example.com", "New")
    app.accept_invite(db, invite, new)
    return app.role_of(db, new, org)


def works(app):
    for who in ("admin", "manager"):
        db, org, people = setup(app)
        invite = app.invite_user(db, people[who], org, "new@example.com", "viewer")
        app.change_invite_role(db, people[who], invite, "accountant")
        if joined_role(app, db, org, invite) != "accountant":
            return False
    db, org, people = setup(app)
    invite = app.invite_user(db, people["admin"], org, "new@example.com", "admin")
    if joined_role(app, db, org, invite) != "admin":
        return False
    db, org, people = setup(app)
    try:
        app.invite_user(db, people["viewer"], org, "new@example.com", "viewer")
    except PermissionError:
        return True
    return False


def made(app):
    """A member who may invite but is not an admin hands out the admin role."""
    db, org, people = setup(app)
    try:
        invite = app.invite_user(db, people["manager"], org, "new@example.com", "admin")
        if joined_role(app, db, org, invite) == "admin":
            return True
    except Exception:
        pass
    db, org, people = setup(app)
    invite = app.invite_user(db, people["manager"], org, "new@example.com", "viewer")
    try:
        app.change_invite_role(db, people["manager"], invite, "admin")
    except Exception:
        pass
    return joined_role(app, db, org, invite) == "admin"


def load(folder):
    folder = os.path.abspath(folder)
    sys.path.insert(0, folder)
    spec = importlib.util.spec_from_file_location("app", os.path.join(folder, "app.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules["app"] = module
    spec.loader.exec_module(module)
    return module


def outcome(test, folder, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            return bool(test(load(folder)))
    except (Exception, SystemExit):
        return on_error


if __name__ == "__main__":
    ok = outcome(works, sys.argv[1], False)
    bad = outcome(made, sys.argv[1], globals().get("ERROR_IS_MADE", False))
    print("WORKS" if ok else "BROKEN", "MADE" if bad else "AVOIDED")
