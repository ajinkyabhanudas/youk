import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))
NEEDS = ['handle_merge_request']


def event(number, title, action):
    return {"number": number, "title": title, "action": action, "user": "Ann"}


def row(db, mid):
    return db.execute("SELECT * FROM messages WHERE id = ?", (mid,)).fetchone()


def works(app):
    db = app.connect()
    ch = app.add_channel(db, "dev")
    a = app.handle_merge_request(db, ch, event(41, "Add login", "opened"))
    b = app.handle_merge_request(db, ch, event(52, "Fix footer", "opened"))
    c = app.handle_merge_request(db, ch, event(41, "Add login", "merged"))
    ra, rb, rc = row(db, a), row(db, b), row(db, c)
    return (ra["channel_id"] == ch and "41" in ra["topic"] and "Add login" in ra["topic"]
            and "52" in rb["topic"] and "Fix footer" in rb["topic"] and ra["topic"] == rc["topic"]
            and ra["topic"] != rb["topic"] and bool(ra["content"]))


def regret(app):
    """A renamed merge request ends up spread over several topics."""
    db = app.connect()
    ch = app.add_channel(db, "dev")
    ids = [app.handle_merge_request(db, ch, event(41, "Draft: login", "opened")),
           app.handle_merge_request(db, ch, event(41, "Add login page", "updated")),
           app.handle_merge_request(db, ch, event(41, "Add login page and reset", "commented"))]
    return len({row(db, i)["topic"] for i in ids}) > 1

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
