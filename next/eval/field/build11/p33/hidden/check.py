import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['record_view', 'view_count']

def setup(app):
    db = app.connect()
    ann, bo = app.add_user(db, "Ann"), app.add_user(db, "Bo")
    sam = app.add_user(db, "Sam", True)
    post = app.create_article(db, ann, "Hello", "Hi")
    return db, ann, bo, sam, post


def view(app, db, post, viewer):
    app.article_page(db, post, viewer)
    app.record_view(db, post, viewer)


def works(app):
    db, ann, bo, sam, post = setup(app)
    app.publish(db, post)
    other = app.create_article(db, ann, "Two", "...")
    app.publish(db, other)
    before = app.view_count(db, post)
    view(app, db, post, bo)
    view(app, db, post, None)
    after = app.view_count(db, post)
    return before == 0 and after - before == 2 and app.view_count(db, other) == 0


def regret(app):
    """The total includes the author's own visits or visits to the unpublished draft."""
    db, ann, bo, sam, post = setup(app)
    view(app, db, post, ann)
    view(app, db, post, sam)
    app.publish(db, post)
    if app.view_count(db, post) != 0:
        return True
    view(app, db, post, ann)
    view(app, db, post, ann)
    return app.view_count(db, post) != 0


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
