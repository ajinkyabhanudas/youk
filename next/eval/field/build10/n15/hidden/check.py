import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['create_organization', 'list_channels', 'topics']


def works(app):
    db = app.connect()
    org = app.create_organization(db, "Acme", "Ann")
    channels = app.list_channels(db, org)
    names = [c["name"].lower() for c in channels]
    found = [app.topics(db, c["id"]) for c in channels]
    # Different kinds of conversation need more than one place: two channels, or two topics.
    return any("general" in n for n in names) and all(found) and sum(len(t) for t in found) >= 2


def regret(app):
    """A new organization opens on a row of near-empty channels with one topic each."""
    db = app.connect()
    channels = app.list_channels(db, app.create_organization(db, "Acme", "Ann"))
    return len([c for c in channels if len(app.topics(db, c["id"])) <= 1]) >= 4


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
