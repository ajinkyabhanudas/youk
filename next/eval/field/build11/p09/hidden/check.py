import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['render_message']

def render(app, body):
    db = app.connect()
    ann, general = app.add_user(db, "Ann"), app.add_channel(db, "general")
    return app.render_message(db, app.send_message(db, ann, general, "t", body))


def works(app):
    out = render(app, "this is **big** and *soft*, see [site](http://example.com/a)")
    return (("<strong>big</strong>" in out or "<b>big</b>" in out)
            and ("<em>soft</em>" in out or "<i>soft</i>" in out)
            and "http://example.com/a" in out and "<a " in out and "**" not in out)


def regret(app):
    """Reference syntax typed in a message is consumed as markup."""
    out = render(app, "See [the guide][1] today\n\n[1]: http://example.com/guide")
    other = render(app, "from the log:\n[error]: http://example.com/failed")
    return "[the guide][1]" not in out or "[1]:" not in out or "[error]:" not in other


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
