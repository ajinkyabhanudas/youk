import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['search_page', 'create_topic']


def forum(app):
    db = app.connect()
    a = app.create_topic(db, "apple apple", "x", "2023-01-01", likes=1, views=2)
    b = app.create_topic(db, "apple", "x", "2023-03-01", likes=2, views=9)
    c = app.create_topic(db, "other", "apple", "2023-02-01", likes=7, views=1)
    return db, a, b, c


def works(app):
    db, a, b, c = forum(app)
    first = app.search_page(db, 1, "apple")
    if (first["order"], list(first["results"])) != ("relevance", [a, b, c]):
        return False
    for user, order, expected in ((2, "latest", [b, c, a]), (3, "likes", [c, b, a]), (4, "views", [b, a, c])):
        if list(app.search_page(db, user, "apple", order=order)["results"]) != expected:
            return False
    return True


def regret(app):
    """A member who prefers latest post picks it, comes back, and is on another order."""
    db, a, b, c = forum(app)
    app.search_page(db, 5, "apple", order="latest")
    return app.search_page(db, 5, "apple")["order"] != "latest"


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
