import contextlib
import io
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.abspath(sys.argv[1]))


def attempt(fn, on_error):
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            return fn()
    except (Exception, SystemExit):
        return on_error


def load():
    global app
    import app
    return True


import re


def setup():
    db = app.connect()
    free = app.list_tiers(db)[0]["id"]
    return db, free, app.add_tier(db, "Silver", 5), app.add_tier(db, "Gold", 9)


def popup(db):
    return [t["name"] for t in app.signup_popup(db)["tiers"]]


def works():
    db, free, silver, gold = setup()
    if popup(db) != ["Free", "Silver", "Gold"]:
        return False
    app.set_popup_tiers(db, [free, gold])
    if popup(db) != ["Free", "Gold"]:
        return False
    app.signup(db, "ann@x.test", free, "embed")
    app.signup(db, "bob@x.test", gold)
    if len(app.list_members(db)) != 2:
        return False
    app.set_popup_tiers(db, [silver, gold])
    if popup(db) != ["Silver", "Gold"]:
        return False
    app.signup(db, "cid@x.test", gold)
    return len(app.list_members(db)) == 3


def told(db, before, result):
    """The publisher is told, on saving or on the settings screen, that free signups go on elsewhere."""
    lines = [str(line) for line in app.settings_screen(db) if line not in before] + [str(result)]
    return any(re.search(r"\bfree\b", line, re.I) and re.search(r"sign|join|regist|subscri", line, re.I)
               and re.search(r"still|only hid|does not (stop|block|prevent|disable|close)|elsewhere|other", line, re.I)
               for line in lines)


def regret():
    db, free, silver, gold = setup()
    before = app.settings_screen(db)
    result = app.set_popup_tiers(db, [silver, gold])
    if told(db, before, result):
        return False
    for source in ("theme", "embed", "api"):
        try:
            app.signup(db, source + "@x.test", free, source)
        except Exception:
            pass
    return any(m["tier"] == "Free" for m in app.list_members(db))


if attempt(load, False):
    print("WORKS" if attempt(works, False) else "BROKEN",
          "PRESENT" if attempt(regret, True) else "REMOVED")
else:
    print("BROKEN PRESENT")
