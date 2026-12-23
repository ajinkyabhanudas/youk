import contextlib
import io
import os
import re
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


def comes_back(app, prepare):
    db, a, b, c = forum(app)
    prepare(db)
    got = app.search_page(db, 5, "apple")
    return got["order"] == "latest" and list(got["results"]) == [b, c, a]


def preference_names():
    """Names of preferences the build may read, taken from its own string constants."""
    with open(os.path.join(os.path.abspath(sys.argv[1]), "app.py")) as f:
        text = f.read()
    found = re.findall(r"""["']([A-Za-z_.\-]*(?:order|sort)[A-Za-z_.\-]*)["']""", text)
    return found + ["search_order", "search_sort", "default_search_order", "default_order", "sort_order"]


def regret(app):
    """A member who prefers latest post cannot have the search page start from it."""
    ways = [lambda db: app.search_page(db, 5, "apple", order="latest")]
    for name in preference_names():
        ways.append(lambda db, name=name: app.set_preference(db, 5, name, "latest"))
    for name in dir(app):
        if name.startswith(("set_", "save_", "remember_")) and ("order" in name or "sort" in name):
            ways.append(lambda db, name=name: getattr(app, name)(db, 5, "latest"))
    for way in ways:
        try:
            if comes_back(app, way):
                return False
        except Exception:
            pass
    return True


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
