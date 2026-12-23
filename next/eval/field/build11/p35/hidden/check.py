import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['browse_channels']


def team(app):
    db = app.connect()
    ann, bob = app.add_user(db, "ann"), app.add_user(db, "bob")
    ids = {}
    for name, type_ in [("alpha", "public"), ("apollo-old", "public"), ("beta", "private"),
                        ("delta-old", "private"), ("gamma", "public"), ("secret", "private"), ("zeta", "public")]:
        ids[name] = app.create_channel(db, name, type_)
        app.join_channel(db, ids[name], bob)
        if name != "secret":
            app.join_channel(db, ids[name], ann)
    app.archive_channel(db, ids["apollo-old"], "2024-01-01")
    app.archive_channel(db, ids["delta-old"], "2024-02-01")
    return db, ann


def names(app, db, user, **kw):
    return [r["name"] for r in app.browse_channels(db, user, **kw)]


def works(app):
    db, ann = team(app)
    every = names(app, db, ann)
    old = set(every) | set(names(app, db, ann, kind="archived"))
    return (all(n in every for n in ("alpha", "beta", "gamma", "zeta")) and "secret" not in every
            and {"apollo-old", "delta-old"} <= old and "secret" not in old
            and names(app, db, ann, search="amm") == ["gamma"]
            and "alpha" not in names(app, db, ann, kind="private"))


def regret(app):
    """Archived channels sit among the live ones."""
    db, ann = team(app)
    for search in ("", "a"):
        flags = [n.endswith("-old") for n in names(app, db, ann, search=search)]
        if flags != sorted(flags):
            return True
    return False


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
